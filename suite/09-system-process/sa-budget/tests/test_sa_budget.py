import hashlib, json, os, struct, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-budget")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Budget(Base):
    def power(self, level, temp=300):
        d = self.t / "p/battery"
        d.mkdir(parents=True, exist_ok=True)
        for k, v in (("type", "Battery"), ("capacity", level), ("status", "Discharging"), ("temp", temp)):
            (d / k).write_text(str(v))

    def env(self):
        return {**os.environ, "SA_BUDGET_POWER": str(self.t / "p"), "SA_BUDGET_NETDEV": str(self.t / "net")}

    def test_runs_and_keeps_exit_code(self):
        self.power(80)
        self.assertEqual(run("--min-battery", "20", "--", "sh", "-c", "exit 5", env=self.env()).returncode, 5)

    def test_unknown_reading_refuses(self):
        r = run("--max-temp", "40", "--", "touch", str(self.t / "x"), env=self.env())
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.t / "x").exists())

    def test_pause_and_resume(self):
        self.power(80)
        out = self.t / "x"
        p = subprocess.Popen([sys.executable, TOOL, "--max-temp", "40", "--interval", "0.2", "--", "sh", "-c",
                              f"echo go; sleep 1; touch {out}"], env=self.env(),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (p.kill(), p.communicate()))
        p.stdout.readline()
        self.power(80, 450)
        self.assertIn("থামানো", p.stderr.readline())
        self.assertRaises(subprocess.TimeoutExpired, p.wait, 2)
        self.power(80, 300)
        self.assertEqual(p.wait(20), 0)
        self.assertTrue(out.exists())

    def test_data_limit(self):
        head = "h\nh\n"
        (self.t / "net").write_text(head + "wlan0: 0 0 0 0 0 0 0 0 0\n")
        cmd = f"printf 'h\\nh\\nwlan0: 9000000 0 0 0 0 0 0 0 0\\n' > {self.t / 'net'}; sleep 5"
        r = run("--max-data", "1", "--interval", "0.2", "--", "sh", "-c", cmd, env=self.env())
        self.assertEqual(r.returncode, 3, r.stderr)


if __name__ == "__main__":
    unittest.main()
