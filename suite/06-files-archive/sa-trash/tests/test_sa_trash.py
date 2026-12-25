import os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-trash")


class SaTrash(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = os.path.realpath(self.tmp.name)
        self.env = dict(os.environ, HOME=os.path.join(self.d, "home"), SA_TRASH=os.path.join(self.d, "home", "tr"))
        os.makedirs(self.env["HOME"])

    def tearDown(self):
        self.tmp.cleanup()

    def put_file(self, name, data="x"):
        path = os.path.join(self.d, name)
        with open(path, "w") as f:
            f.write(data)
        return path

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], cwd=self.d, env=self.env, capture_output=True, text=True)

    def trash(self, name):
        r = self.run_tool("put", name)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.split()[0]

    def test_put_and_restore(self):
        a = self.put_file("a", "data")
        ident = self.trash("a")
        self.assertFalse(os.path.exists(a))
        self.assertIn(a, self.run_tool("list").stdout)
        self.assertEqual(self.run_tool("restore", ident).returncode, 0)
        with open(a) as f:
            self.assertEqual(f.read(), "data")

    def test_restore_never_overwrites(self):
        self.put_file("a", "old")
        ident = self.trash("a")
        a = self.put_file("a", "new")
        self.assertEqual(self.run_tool("restore", ident).returncode, 2)
        with open(a) as f:
            self.assertEqual(f.read(), "new")
        self.assertEqual(self.run_tool("restore", ident, "--to", "b").returncode, 0)

    def test_symlink_moves_link_only(self):
        target = self.put_file("t")
        os.symlink(target, os.path.join(self.d, "l"))
        self.trash("l/")
        self.assertTrue(os.path.exists(target))
        self.assertFalse(os.path.lexists(os.path.join(self.d, "l")))

    def test_dangerous_paths_refused(self):
        self.put_file("a")
        self.trash("a")
        for arg in (".", "..", "/", self.env["HOME"], self.d, self.env["SA_TRASH"]):
            self.assertEqual(self.run_tool("put", arg).returncode, 2, arg)
        self.assertTrue(os.path.isdir(self.env["SA_TRASH"]))

    def test_empty_needs_yes(self):
        self.put_file("a")
        self.trash("a")
        self.run_tool("empty")
        self.assertIn("/a", self.run_tool("list").stdout)
        self.run_tool("empty", "--older", "1", "--yes")
        self.assertIn("/a", self.run_tool("list").stdout)
        self.run_tool("empty", "--yes")
        self.assertEqual(self.run_tool("list").stdout, "")

    def test_foreign_folder_untouched(self):
        other = os.path.join(self.env["SA_TRASH"], "keep")
        os.makedirs(other)
        self.run_tool("empty", "--yes")
        self.assertTrue(os.path.isdir(other))

    def test_partial_failure(self):
        a = self.put_file("a")
        self.assertEqual(self.run_tool("put", "missing", "a").returncode, 2)
        self.assertFalse(os.path.exists(a))


if __name__ == "__main__":
    unittest.main()
