import fcntl, os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-auto")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Auto(Base):
    def sa(self, *a):
        env = {**os.environ, "SA_AUTO_HOME": str(self.t / "a"), "SA_AUTO_POWER": str(self.t / "p"),
               "SA_AUTO_IFCONFIG": str(self.t / "if")}
        return run(*a, env=env, cwd=self.t)

    def power(self, level):
        d = self.t / "p/battery"
        d.mkdir(parents=True, exist_ok=True)
        for k, v in (("type", "Battery"), ("capacity", level), ("status", "Discharging")):
            (d / k).write_text(str(v))

    def count(self):
        f = self.t / "n"
        return len(f.read_text().split()) if f.exists() else 0

    def test_fires_only_on_change(self):
        self.sa("add", "low", "--when", "battery-below", "--value", "20", "--", "sh", "-c", "echo x >> n")
        for level, want in ((80, 0), (10, 1), (9, 1), (50, 1), (15, 2)):
            self.power(level)
            self.assertEqual(self.sa("once").returncode, 0)
            self.assertEqual(self.count(), want, level)

    def test_every_and_wifi(self):
        (self.t / "if").write_text("lo: flags=1\n    inet 127.0.0.1\nwlan0: flags=1\n    inet 192.168.1.5\n")
        self.sa("add", "w", "--when", "wifi-on", "--", "sh", "-c", "echo x >> n")
        self.sa("add", "e", "--when", "every", "--value", "1h", "--", "sh", "-c", "echo x >> n")
        self.sa("once")
        self.sa("once")
        self.assertEqual(self.count(), 2)

    def test_validation(self):
        for a in (("every", "0s"), ("at", "25:00"), ("battery-below", "200")):
            self.assertEqual(self.sa("add", "x", "--when", a[0], "--value", a[1], "--", "true").returncode, 2)


if __name__ == "__main__":
    unittest.main()
