import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-secret-scan")
# Fake values, joined here so this file does not look like it holds secrets.
AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
GITHUB = "ghp_" + "b2" * 18
KEY = "-----BEGIN " + "RSA PRIVATE KEY-----"
PASS = "hunter2" + "hunter2"
AWS2 = "AKIA" + "QRSTUVWXYZ234567"


class SaSecretScan(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)

    def put(self, rel, data, mode=0o644):
        path = os.path.join(self.d, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        os.chmod(path, mode)

    def scan(self, *args):
        r = subprocess.run([sys.executable, TOOL, self.d, "--json", *args], capture_output=True, text=True)
        out = json.loads(r.stdout) if r.stdout else {"findings": []}
        for secret in (AWS, AWS2, GITHUB, PASS):
            self.assertNotIn(secret, r.stdout + r.stderr)
        return r.returncode, out

    def codes(self, *args):
        code, out = self.scan(*args)
        return code, sorted((i["file"], i["line"], i["code"]) for i in out["findings"])

    def test_finds_and_masks(self):
        self.put("a/b/config.py", 'x = 1\nkey = "%s"\ntoken = "%s"\npassword = "%s"\n' % (AWS, GITHUB, PASS))
        self.assertEqual(self.codes(), (1, [("a/b/config.py", 2, "aws-access-key"), ("a/b/config.py", 3, "github-token"),
                                           ("a/b/config.py", 4, "password-assignment")]))

    def test_secret_files_by_name_but_not_templates(self):
        self.put(".env", "A=1\n", 0o600)
        self.put(".env.example", "A=\n")
        self.put("sub/id_rsa", "not really a key\n", 0o600)
        self.put("app.jks", b"\x00\x01binary", 0o600)
        self.put("id_rsa.pub", "ssh-rsa AAAA\n")
        self.assertEqual(self.codes(), (1, [(".env", 0, "secret-file"), ("app.jks", 0, "secret-file"),
                                           ("sub/id_rsa", 0, "private-key-file")]))

    def test_private_key_permissions(self):
        self.put("k.pem", KEY + "\nMIIE\n", 0o644)
        codes = [c for _, _, c in self.codes()[1]]
        self.assertEqual(sorted(codes), ["key-permissions", "private-key"])
        self.put("k.pem", KEY + "\nMIIE\n", 0o600)
        self.assertEqual([c for _, _, c in self.codes()[1]], ["private-key"])

    def test_skips_symlinks_binaries_big_files_and_default_folders(self):
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        outside = other.name
        with open(os.path.join(outside, "s.txt"), "w") as f:
            f.write("k = %s\n" % AWS)
        os.symlink(os.path.join(outside, "s.txt"), os.path.join(self.d, "link.txt"))
        self.put("bin.dat", b"\x00" + AWS.encode())
        self.put("big.txt", ("x" * 100 + "\n") * 50 + AWS)
        self.put(".git/config", "k = %s\n" % AWS)
        self.put("node_modules/m.js", "k = %s\n" % AWS)
        code, out = self.scan("--max-size", "1000")
        self.assertEqual(code, 0)
        self.assertEqual((out["skipped_binary"], out["skipped_large"]), (1, ["big.txt"]))
        self.assertEqual(self.codes("--no-default-skip", "--max-size", "1000")[1], [(".git/config", 1, "aws-access-key"), ("node_modules/m.js", 1, "aws-access-key")])

    def test_long_lines_and_window_edges(self):
        for offset in (0, 4700, 4990, 20000):
            self.put("m.js", "a" * offset + " " + AWS + " tail\n")
            self.assertEqual(self.codes()[1], [("m.js", 1, "aws-access-key")], offset)

    def test_placeholders_markers_and_ignore(self):
        self.put("c.txt", 'password = "changeme123"\napi_key: "${API_KEY}"\nk = "%s" # sa-allow-secret\n' % AWS)
        self.put("skipme.txt", "k = %s\n" % AWS)
        self.assertEqual(self.codes("--ignore", "skipme.txt"), (0, []))

    def test_baseline_roundtrip_stores_no_secrets(self):
        self.put("a.txt", "k = %s\n" % AWS)
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        base = os.path.join(other.name, "base.json")
        r = subprocess.run([sys.executable, TOOL, self.d, "--write-baseline", base], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        with open(base) as f:
            self.assertNotIn(AWS, f.read())
        self.assertEqual(self.codes("--baseline", base), (0, []))
        self.put("b.txt", "k = %s\n" % GITHUB)
        self.assertEqual(self.codes("--baseline", base), (1, [("b.txt", 1, "github-token")]))
        self.put("a.txt", "k = %s\nother\n" % AWS)
        self.assertEqual(self.codes("--baseline", base)[1], [("b.txt", 1, "github-token")])
        self.put("a.txt", "k = %s\nk2 = %s\n" % (AWS, AWS2))  # a different key of the same kind must still be reported
        code, out = self.scan("--baseline", base)
        self.assertEqual((code, [(i["file"], i["line"]) for i in out["findings"] if i["file"] == "a.txt"]), (1, [("a.txt", 2)]))
        again = subprocess.run([sys.executable, TOOL, self.d, "--write-baseline", base], capture_output=True)
        self.assertEqual(again.returncode, 2)

    def test_errors(self):
        r = subprocess.run([sys.executable, TOOL, os.path.join(self.d, "none")], capture_output=True)
        self.assertEqual(r.returncode, 2)
        r = subprocess.run([sys.executable, TOOL, self.d, "--baseline", os.path.join(self.d, "none.json")], capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
