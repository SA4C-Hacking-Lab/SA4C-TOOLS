import json, os, signal, subprocess, sys, tempfile, time, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-cage")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=60, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


HAS_FS = "ABI" in run("--status").stdout


class Cage(Base):
    @unittest.skipUnless(HAS_FS, "no Landlock")
    def test_files(self):
        ok, no = self.t / "ok", self.t / "no"
        ok.mkdir()
        no.mkdir()
        (no / "secret").write_text("hidden")
        r = run("--rw", str(ok), "--", "sh", "-c", f"echo hi > {ok}/f; cat {no}/secret; echo x > {no}/new")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("hidden", r.stdout)
        self.assertEqual((ok / "f").read_text(), "hi\n")
        self.assertFalse((no / "new").exists())
        r = run("--ro", str(no), "--", "cat", str(no / "secret"))
        self.assertEqual(r.stdout, "hidden", r.stderr)

    def test_network(self):
        base = [] if HAS_FS else ["--no-fs-limit"]
        code = "import socket; socket.socket(socket.AF_INET); print('open')"
        self.assertIn("PermissionError", run(*base, "--", sys.executable, "-c", code).stderr)
        self.assertEqual(run(*base, "--net", "--", sys.executable, "-c", code).stdout, "open\n")
        unix = "import socket; socket.socket(socket.AF_UNIX); print('unix')"
        self.assertEqual(run(*base, "--", sys.executable, "-c", unix).stdout, "unix\n")

    def test_errors(self):
        self.assertEqual(run("--").returncode, 126)
        self.assertEqual(run("--rw", "/no/such/dir", "--", "true").returncode, 126)


if __name__ == "__main__":
    unittest.main()
