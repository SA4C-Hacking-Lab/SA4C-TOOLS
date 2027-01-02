import json, os, signal, subprocess, sys, tempfile, time, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-blackbox")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Box(Base):
    def env(self):
        return {**os.environ, "SA_BLACKBOX_HOME": str(self.t / "b")}

    def sa(self, *a):
        return run(*a, env=self.env())

    def test_failure_is_kept_and_redacted(self):
        r = self.sa("run", "--", "sh", "-c", "echo before; echo token=abc123; exit 3")
        self.assertEqual(r.returncode, 3)
        out = self.sa("last").stdout
        self.assertIn("before", out)
        self.assertIn("exit 3", out)
        self.assertNotIn("abc123", out)

    def test_success_is_dropped(self):
        self.assertEqual(self.sa("run", "--", "true").returncode, 0)
        self.assertIn("নেই", self.sa("last").stdout)

    def test_signal_and_recorder_killed(self):
        self.assertEqual(self.sa("run", "--", "sh", "-c", "kill -9 $$").returncode, 137)
        self.assertIn("SIGKILL", self.sa("last").stdout)
        self.sa("clear")
        p = subprocess.Popen([sys.executable, TOOL, "run", "--", "sh", "-c", "echo alive; exec sleep 8"],
                             env=self.env(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
        self.addCleanup(p.stdout.close)
        p.stdout.readline()
        time.sleep(3)
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        out = self.sa("last").stdout
        self.assertIn("alive", out)
        self.assertIn("হঠাৎ বন্ধ", out)


if __name__ == "__main__":
    unittest.main()
