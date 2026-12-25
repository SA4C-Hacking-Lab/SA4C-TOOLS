import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-envfile")
SECRET = "s3cr3t-VALUE-12345"  # sa-allow-secret


class SaEnvfile(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def put(self, name, text, mode=0o600):
        path = os.path.join(self.d, name)
        with open(path, "wb") as f:
            f.write(text if isinstance(text, bytes) else text.encode("utf-8"))
        os.chmod(path, mode)
        return path

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, encoding="utf-8",
                              env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def codes(self, text, *extra, mode=0o600):
        path = self.put(".env", text, mode)
        r = self.run_tool("check", path, "--json", *extra)
        self.assertNotIn(SECRET, r.stdout + r.stderr)
        return r.returncode, sorted(i["code"] for i in json.loads(r.stdout)["issues"]) if r.stdout else []

    def test_clean(self):
        text = "# comment\nA=1\nexport B='two words'\nC=\"line1\nline2\"\nD=x # note\nE_F.G-H=ok\n"
        self.assertEqual(self.codes(text), (0, []))

    def test_problems(self):
        text = ("A = 1\nA=2\n1BAD=x\nnoequals\nB=has space\nC=$(whoami)\nD=trail  \nE=\"x\" junk\n")
        code, codes = self.codes(text)
        self.assertEqual(code, 1)
        for expected in ("space-around-equals", "duplicate", "syntax", "unquoted-space", "command-substitution", "after-quote"):
            self.assertIn(expected, codes)
        self.assertEqual(self.codes("A=\"never closed\nB=2\n")[1], ["unclosed-quote"])

    def test_empty_is_only_information(self):
        self.assertEqual(self.codes("A=\nB=''\n"), (0, ["empty-value", "empty-value"]))

    def test_file_level_problems(self):
        self.assertEqual(self.codes(b"\xef\xbb\xbfA=1\r\nB=2\r\n".decode("utf-8"))[1], ["bom", "crlf"])
        self.assertIn("permissions", self.codes("A=1\n", mode=0o644)[1])
        path = self.put("bad", b"A=\xff\xfe\n")
        result = self.run_tool("check", path, "--json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual([i["code"] for i in json.loads(result.stdout)["issues"]], ["encoding"])

    def test_templates_may_be_world_readable(self):
        path = self.put(".env.example", "A=\n", mode=0o644)
        self.assertEqual(self.run_tool("check", path).returncode, 0)
        path = self.put(".env.local", "A=1\n", mode=0o644)
        self.assertEqual(self.run_tool("check", path).returncode, 1)

    def test_example_comparison(self):
        example = self.put(".env.example", "A=\nB=\nC=\n")
        code, codes = self.codes("A=1\nD=%s\n" % SECRET, "--example", example)
        self.assertEqual(codes, ["extra-key", "missing-key", "missing-key"])
        self.assertEqual(code, 1)

    def test_values_never_printed(self):
        path = self.put(".env", "TOKEN=%s\nBROKEN=\"%s\n" % (SECRET, SECRET))
        other = self.put("other", "TOKEN=different\nNEW=1\n")
        for args in (["check", path], ["keys", path], ["mask", path], ["diff", path, other], ["check", path, "--json"]):
            r = self.run_tool(*args)
            self.assertNotIn(SECRET, r.stdout + r.stderr, args)
        self.assertIn("TOKEN=***", self.run_tool("mask", self.put("m", "TOKEN=%s\nE=\n" % SECRET)).stdout)
        out = self.run_tool("diff", self.put("a", "X=1\nS=same\nD=1\n"), self.put("b", "Y=1\nS=same\nD=2\n")).stdout
        lines = sorted(l.split(": ", 1) for l in out.splitlines())
        self.assertEqual([(l[0].split()[0], l[1]) for l in lines], [("different", "D"), ("only", "X"), ("only", "Y")])
        self.assertNotIn("S", [l[1] for l in lines])

    def test_keys_and_errors(self):
        path = self.put("k", "export A=1\n#B=2\nC=3\n")
        self.assertEqual(self.run_tool("keys", path).stdout.split(), ["A", "C"])
        self.assertEqual(self.run_tool("check", os.path.join(self.d, "none")).returncode, 2)
        self.assertEqual(self.run_tool("nonsense").returncode, 2)

    def test_stdin_and_big_file(self):
        r = subprocess.run([sys.executable, TOOL, "keys", "-"], input=b"A=1\n", capture_output=True)
        self.assertEqual(r.stdout.split(), [b"A"])
        self.assertEqual(self.run_tool("check", self.put("big", b"A=" + b"x" * (3 << 20))).returncode, 2)


if __name__ == "__main__":
    unittest.main()
