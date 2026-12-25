import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-sub")
PY = sys.executable


class Case(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name

    def write(self, name, data):
        p = os.path.join(self.d, name)
        with open(p, "wb") as f:
            f.write(data.encode() if isinstance(data, str) else data)
        return p

    def read(self, p):
        with open(p, "rb") as f:
            return f.read()

    def run_tool(self, *args, data=None, env=None):
        r = subprocess.run([PY, "-B", TOOL, *args], input=data.encode() if data else None, capture_output=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8", **(env or {})), timeout=60)
        return r.returncode, r.stdout.decode(), r.stderr.decode()

    def test_preview_then_apply_keeps_mode_and_crlf(self):
        p = self.write("a.txt", "one two one\r\n")
        os.chmod(p, 0o750)
        code, out, _ = self.run_tool("one", "1\\g", self.d)
        self.assertEqual((code, self.read(p)), (0, b"one two one\r\n"))
        self.assertIn("Found 2", out)
        self.run_tool("one", "1\\g", self.d, "--apply", "--backup")
        self.assertEqual(self.read(p), b"1\\g two 1\\g\r\n")
        self.assertEqual(self.read(p + ".bak"), b"one two one\r\n")
        self.assertEqual(os.stat(p).st_mode & 0o777, 0o750)

    def test_existing_backup_changes_nothing(self):
        a, b = self.write("a", "x"), self.write("b", "x")
        self.write("b.bak", "keep")
        self.assertEqual(self.run_tool("x", "y", a, b, "--apply", "--backup")[0], 2)
        self.assertEqual((self.read(a), self.read(b), self.read(b + ".bak")), (b"x", b"x", b"keep"))

    def test_skips_binary_symlink_and_bad_regex(self):
        p = self.write("bin", b"x\0x")
        real = self.write("real", "x")
        os.symlink(real, os.path.join(self.d, "link"))
        self.run_tool("x", "y", os.path.join(self.d, "link"), p, "--apply")
        self.assertEqual((self.read(p), self.read(real)), (b"x\0x", b"x"))
        self.assertEqual(self.run_tool("-r", "(", "y", p)[0], 2)
        self.assertEqual(self.run_tool("zzz", "y", real)[0], 1)


if __name__ == "__main__":
    unittest.main()
