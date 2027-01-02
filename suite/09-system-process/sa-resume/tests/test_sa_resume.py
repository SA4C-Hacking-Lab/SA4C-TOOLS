import fcntl, os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-resume")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Resume(Base):
    def sa(self, *a, **kw):
        return run(*a, env={**os.environ, "SA_RESUME_HOME": str(self.t / "r")}, cwd=self.t, **kw)

    def test_continues_from_failed_step(self):
        self.sa("new", "j", "-", input="echo one >> log\ntest -f ok\necho three >> log\n")
        self.assertEqual(self.sa("run", "j").returncode, 1)
        (self.t / "ok").touch()
        self.assertEqual(self.sa("all").returncode, 0)
        self.assertEqual((self.t / "log").read_text(), "one\nthree\n")
        self.assertIn("3/3", self.sa("list").stdout)

    def test_killed_runner(self):
        # the step kills sa-resume itself the first time, like Android would
        self.sa("new", "k", "-", input="echo a >> log\ntest -f m || { touch m; kill -9 $PPID; }\necho b >> log\n")
        self.assertEqual(self.sa("run", "k").returncode, -9)
        self.assertEqual(self.sa("run", "k").returncode, 0)
        self.assertEqual((self.t / "log").read_text(), "a\nb\n")

    def test_no_double_run(self):
        self.sa("new", "j", "-", input="true\n")
        with open(self.t / "r/j.json.lock", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            self.assertEqual(self.sa("run", "j").returncode, 2)
        self.assertEqual(self.sa("new", "../x", "-", input="true\n").returncode, 2)


if __name__ == "__main__":
    unittest.main()
