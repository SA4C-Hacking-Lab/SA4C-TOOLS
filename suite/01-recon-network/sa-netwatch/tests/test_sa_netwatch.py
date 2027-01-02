import os, re, socket, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-netwatch")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


HEAD = "  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode\n"


def row(rem, uid, st="01"):
    return f"   0: 0100000A:9C40 {rem} {st} 00000000:00000000 00:00000000 00000000 {uid} 0 1\n"


class Watch(Base):
    def sa(self, *a):
        env = {**os.environ, "SA_NETWATCH_PROC": str(self.t), "SA_NETWATCH_PACKAGES": str(self.t / "pm")}
        return run("--source", "local", *a, env=env)

    def test_parse(self):
        (self.t / "pm").write_text("package:com.demo.app uid:10123\n")
        (self.t / "tcp").write_text(HEAD + row("04030201:01BB", 10123) + row("0100007F:0050", 10123)
                                    + row("00000000:0000", 10123, "0A"))
        (self.t / "tcp6").write_text(HEAD + row("0000000000000000FFFF000008080808:01BB", 1010123)
                                     + row("B80D0120000000000000000001000000:0035", 0))
        r = self.sa()
        self.assertEqual(r.returncode, 0, r.stderr)
        for want in ("com.demo.app", "1.2.3.4 : 443", "8.8.8.8 : 443", "2001:db8::1 : 53", "root"):
            self.assertIn(want, r.stdout)
        self.assertNotIn("127.0.0.1", r.stdout)
        self.assertIn("127.0.0.1", self.sa("--all").stdout)
        self.assertNotIn("root", self.sa("--app", "demo").stdout)

    def test_unreadable(self):
        r = self.sa()
        self.assertEqual(r.returncode, 2)
        self.assertIn("root", r.stderr)


if __name__ == "__main__":
    unittest.main()
