import fcntl, os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-shift")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Shift(Base):
    def sa(self, *a):
        env = {**os.environ, "SA_SHIFT_HOME": str(self.t / "c"), "PATH": f"{self.t}:{os.environ['PATH']}"}
        return run(*a, env=env, cwd=self.t)

    def setUp(self):
        super().setUp()
        fake = self.t / "ssh"  # runs the "remote" script on this machine
        fake.write_text('#!/bin/sh\nfor last; do :; done\nexec sh -c "$last"\n')
        fake.chmod(0o755)
        self.assertEqual(self.sa("add", "pc", "me@host").returncode, 0)
        (self.t / "in.txt").write_text("hello\n")

    def test_roundtrip_and_no_overwrite(self):
        args = ("run", "pc", "-i", "in.txt", "-o", "out.txt", "--", "sh", "-c", "tr a-z A-Z < in.txt > out.txt")
        r = self.sa(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.t / "shift-out/out.txt").read_text(), "HELLO\n")
        self.assertEqual(self.sa(*args).returncode, 2)

    def test_failures(self):
        self.assertEqual(self.sa("run", "pc", "--", "sh", "-c", "exit 7").returncode, 7)
        self.assertEqual(self.sa("run", "pc", "-i", "../x", "--", "true").returncode, 2)
        self.assertEqual(self.sa("add", "bad", "-oProxyCommand=x").returncode, 2)
        r = self.sa("run", "pc", "-o", "l", "--", "ln", "-s", "/etc/passwd", "l")
        self.assertEqual(r.returncode, 2, r.stdout)


if __name__ == "__main__":
    unittest.main()
