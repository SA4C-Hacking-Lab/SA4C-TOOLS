import os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-venv")


class SaVenv(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120,
                              env=dict(os.environ, SA_VENVS=os.path.join(self.d, "envs")))

    def make(self):
        r = self.run_tool("create", "demo", "--no-pip")
        self.assertEqual(r.returncode, 0, r.stderr)
        return os.path.join(self.d, "envs", "demo")

    def test_create_list_run(self):
        path = self.make()
        self.assertEqual(self.run_tool("list").stdout, "demo\n")
        self.assertEqual(self.run_tool("path", "demo").stdout.strip(), path)
        r = self.run_tool("run", "demo", "--", "python", "-c", "import sys; print(sys.prefix); sys.exit(7)")
        self.assertEqual((r.returncode, os.path.realpath(r.stdout.strip())), (7, path))

    def test_duplicate_kept(self):
        self.make()
        self.assertEqual(self.run_tool("create", "demo", "--no-pip").returncode, 2)
        self.assertEqual(self.run_tool("list").stdout, "demo\n")

    def test_remove_needs_yes(self):
        path = self.make()
        self.assertEqual(self.run_tool("remove", "demo").returncode, 1)
        self.assertTrue(os.path.isdir(path))
        self.assertEqual(self.run_tool("remove", "demo", "--yes").returncode, 0)
        self.assertFalse(os.path.exists(path))

    def test_only_real_environments_removed(self):
        other = os.path.join(self.d, "envs", "data")
        os.makedirs(other)
        self.assertEqual(self.run_tool("remove", "data", "--yes").returncode, 2)
        self.assertTrue(os.path.isdir(other))
        for bad in ("..", "../x", "/tmp", ".hidden", ""):
            self.assertEqual(self.run_tool("create", bad).returncode, 2, bad)

    def test_bad_run(self):
        self.make()
        self.assertEqual(self.run_tool("run", "demo").returncode, 2)
        self.assertEqual(self.run_tool("run", "demo", "no-such-command").returncode, 2)


if __name__ == "__main__":
    unittest.main()
