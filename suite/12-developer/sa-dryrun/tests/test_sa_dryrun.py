import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-dryrun")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Dry(Base):
    def setUp(self):
        super().setUp()
        self.d = self.t / "w"
        self.d.mkdir()
        (self.d / "a").write_text("one\n")

    def test_preview_leaves_original(self):
        r = run(str(self.d), "--", "sh", "-c", "echo two >> a; echo n > new")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("+two", r.stdout)
        self.assertIn("new", r.stdout)
        self.assertEqual((self.d / "a").read_text(), "one\n")
        self.assertFalse((self.d / "new").exists())

    def test_inner_absolute_symlink_stays_in_copy(self):
        os.symlink(self.d / "a", self.d / "ln")
        self.assertEqual(run(str(self.d), "--", "sh", "-c", "echo x > ln").returncode, 0)
        self.assertEqual((self.d / "a").read_text(), "one\n")

    def test_refuses_outside_symlink_and_full_path(self):
        self.assertEqual(run(str(self.d), "--", "rm", str(self.d / "a")).returncode, 2)
        (self.t / "out").write_text("keep")
        os.symlink(self.t / "out", self.d / "ln")
        self.assertEqual(run(str(self.d), "--", "sh", "-c", "echo x > ln").returncode, 2)
        self.assertEqual((self.t / "out").read_text(), "keep")

    def test_reports_escape(self):
        hidden = self.t / "p"
        hidden.write_text(str(self.d))
        r = run(str(self.d), "--", "sh", "-c", 'echo x > "$(cat "$0")/a"', str(hidden))
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
