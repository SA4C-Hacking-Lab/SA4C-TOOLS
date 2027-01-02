import json, os, select, subprocess, sys, tempfile, time, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-canary")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=120, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Canary(Base):
    def env(self):
        return {**os.environ, "SA_CANARY_HOME": str(self.t / "h")}

    def sa(self, *a):
        return run(*a, env=self.env())

    def test_check_and_safety(self):
        real = self.t / "real"
        real.write_text("mine")
        self.assertEqual(self.sa("plant", str(real)).returncode, 2)
        self.assertEqual(real.read_text(), "mine")
        trap = self.t / "x.env"
        self.sa("plant", str(trap))
        self.assertEqual(self.sa("check").returncode, 0)
        trap.write_text("changed")
        self.assertEqual(self.sa("check").returncode, 1)
        self.sa("remove", str(trap))
        self.assertTrue(trap.exists())

    def test_watch_sees_a_read(self):
        trap = self.t / "pass.txt"
        self.sa("plant", str(trap))
        mark = self.t / "ran"
        p = subprocess.Popen([sys.executable, TOOL, "watch", "--", "touch", str(mark)], env=self.env(),
                             stdout=subprocess.PIPE)
        self.addCleanup(lambda: (p.kill(), p.communicate()))

        def wait_for(text):
            got, end = b"", time.time() + 20
            while text.encode() not in got and time.time() < end:
                if select.select([p.stdout], [], [], 1)[0]:
                    got += os.read(p.stdout.fileno(), 4096)
            self.assertIn(text, got.decode(errors="replace"))

        wait_for("পাহারা চলছে")
        trap.read_text()
        wait_for("পড়া হয়েছে")
        trap.unlink()
        wait_for("মুছে ফেলা")
        time.sleep(0.5)
        self.assertTrue(mark.exists())


if __name__ == "__main__":
    unittest.main()
