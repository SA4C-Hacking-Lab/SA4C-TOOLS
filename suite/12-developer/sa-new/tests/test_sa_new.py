import os, shutil, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-new")


class SaNew(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def run_in(self, cwd, *command):
        return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60)

    def new(self, kind, name):
        return self.run_in(self.d, sys.executable, TOOL, kind, name)

    def test_python_project_works(self):
        self.assertEqual(self.new("python", "test").returncode, 0)
        project = os.path.join(self.d, "test")
        self.assertEqual(self.run_in(project, sys.executable, "-B", "main.py", "x").stdout, "Hello, x!\n")
        r = self.run_in(project, sys.executable, "-B", "-m", "unittest")
        self.assertIn("Ran 1 test", r.stderr)
        self.assertEqual(r.returncode, 0)

    @unittest.skipUnless(shutil.which("bash"), "bash not installed")
    def test_bash_project_works(self):
        self.new("bash", "s1")
        project = os.path.join(self.d, "s1")
        self.assertEqual(self.run_in(project, "bash", "run.sh", "a b").stdout, "Hello, a b!\n")
        self.assertTrue(os.access(os.path.join(project, "run.sh"), os.X_OK))

    def test_web_project(self):
        self.new("web", "site")
        with open(os.path.join(self.d, "site", "index.html"), encoding="utf-8") as f:
            page = f.read()
        self.assertIn("<title>site</title>", page)
        self.assertNotIn("@NAME@", page)

    def test_never_overwrites(self):
        os.mkdir(os.path.join(self.d, "keep"))
        self.assertEqual(self.new("web", "keep").returncode, 2)
        self.assertEqual(os.listdir(os.path.join(self.d, "keep")), [])

    def test_bad_names(self):
        for name in ("../x", "a/b", "1x", ".x", "a b", ""):
            self.assertEqual(self.new("python", name).returncode, 2, name)
        self.assertEqual(os.listdir(self.d), [])


if __name__ == "__main__":
    unittest.main()
