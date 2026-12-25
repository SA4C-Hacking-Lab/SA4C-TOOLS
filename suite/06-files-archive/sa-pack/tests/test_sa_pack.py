import os, subprocess, sys, tarfile, tempfile, unittest, zipfile

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-pack")


class SaPack(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.put("p/a.txt", "a")
        self.put("p/sub/b.txt", "b")
        self.put("p/.env", "SECRET=1")
        self.put("p/.git/config", "x")

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, data):
        path = os.path.join(self.d, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(data)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], cwd=self.d, capture_output=True, text=True)

    def names(self, out):
        path = os.path.join(self.d, out)
        if out.endswith(".zip"):
            with zipfile.ZipFile(path) as z:
                return z.namelist()
        with tarfile.open(path) as t:
            return t.getnames()

    def test_default_ignore(self):
        for out in ("o.zip", "o.tar.gz"):
            self.assertEqual(self.run_tool("p", out).returncode, 0)
            self.assertEqual(self.names(out), ["a.txt", "sub/b.txt"])

    def test_reproducible(self):
        for ext in (".zip", ".tgz"):
            self.run_tool("p", "one" + ext)
            os.utime(os.path.join(self.d, "p", "a.txt"), (10**9, 10**9))
            self.run_tool("p", "two" + ext)
            with open(os.path.join(self.d, "one" + ext), "rb") as a, open(os.path.join(self.d, "two" + ext), "rb") as b:
                self.assertEqual(a.read(), b.read())

    def test_saignore_and_exclude(self):
        self.put("p/.saignore", "# c\nsub/\n")
        self.run_tool("p", "o.zip", "-x", "a.*")
        self.assertEqual(self.names("o.zip"), [".saignore"])

    def test_no_overwrite(self):
        self.put("o.zip", "keep")
        self.assertEqual(self.run_tool("p", "o.zip").returncode, 2)
        with open(os.path.join(self.d, "o.zip")) as f:
            self.assertEqual(f.read(), "keep")

    def test_output_inside_source(self):
        self.assertEqual(self.run_tool("p", "p/o.zip").returncode, 0)
        self.assertEqual(self.names("p/o.zip"), ["a.txt", "sub/b.txt"])

    def test_links_skipped(self):
        os.symlink("/etc", os.path.join(self.d, "p", "l"))
        r = self.run_tool("p", "o.zip")
        self.assertIn("skipped", r.stderr)
        self.assertNotIn("l", self.names("o.zip"))

    def test_bad_input(self):
        self.assertEqual(self.run_tool("p", "o.rar").returncode, 2)
        self.assertEqual(self.run_tool("none", "o.zip").returncode, 2)
        self.assertEqual(sorted(os.listdir(self.d)), ["p"])


if __name__ == "__main__":
    unittest.main()
