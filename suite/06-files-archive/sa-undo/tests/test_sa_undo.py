import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-undo")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Undo(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name).resolve() / "work"
        self.d.mkdir()
        self.env = {**os.environ, "SA_UNDO_HOME": t.name + "/store"}
        (self.d / "a.txt").write_text("one")
        (self.d / "sub").mkdir()
        (self.d / "sub/b").write_text("two")
        os.symlink("a.txt", self.d / "ln")
        (self.d / "sub/b").chmod(0o700)

    def sa(self, *a):
        return run(*a, env=self.env)

    def test_run_then_restore_everything(self):
        r = self.sa("run", str(self.d), "--", "sh", "-c",
                    "cd '%s' && echo bad>a.txt && rm -r sub ln && echo x>new && echo y>sub" % self.d)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.sa("restore").returncode, 0)
        self.assertEqual((self.d / "a.txt").read_text().strip(), "bad")  # preview only
        r = self.sa("restore", "--yes", "--remove-new")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.d / "a.txt").read_text(), "one")
        self.assertEqual((self.d / "sub/b").read_text(), "two")
        self.assertEqual((self.d / "sub/b").stat().st_mode & 0o777, 0o700)
        self.assertEqual(os.readlink(self.d / "ln"), "a.txt")
        self.assertFalse((self.d / "new").exists())
        # the restore itself can be undone
        self.assertEqual(self.sa("restore", "--yes", "--remove-new").returncode, 0)
        self.assertEqual((self.d / "a.txt").read_text().strip(), "bad")
        self.assertTrue((self.d / "new").exists())

    def test_never_writes_through_symlink(self):
        outside = self.d.parent / "outside"
        outside.mkdir()
        self.sa("save", str(self.d))
        (self.d / "sub/b").unlink()
        (self.d / "sub").rmdir()
        os.symlink(outside, self.d / "sub")
        r = self.sa("restore", "--yes")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.d / "sub").is_symlink())

    def test_damaged_store_changes_nothing(self):
        self.sa("save", str(self.d))
        for obj in (self.d.parent / "store/objects").iterdir():
            obj.write_text("broken")
        (self.d / "a.txt").write_text("new")
        self.assertEqual(self.sa("restore", "--yes").returncode, 2)
        self.assertEqual((self.d / "a.txt").read_text(), "new")

    def test_refusals_and_exit_code(self):
        self.assertEqual(self.sa("save", "/").returncode, 2)
        self.assertEqual(self.sa("save", str(self.d), "--max-mb", "0").returncode, 2)
        self.assertEqual(self.sa("run", str(self.d), "--", "sh", "-c", "exit 7").returncode, 7)
        self.assertEqual(self.sa("prune", "--keep", "1").returncode, 0)


if __name__ == "__main__":
    unittest.main()
