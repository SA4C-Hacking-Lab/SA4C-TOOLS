import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-organize")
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

    def test_preview_apply_undo(self):
        self.write("a.jpg", "1")
        self.write("b.pdf", "2")
        self.write(".hidden", "3")
        self.assertIn("a.jpg -> images/a.jpg", self.run_tool(self.d)[1])
        self.assertTrue(os.path.exists(self.d + "/a.jpg"))
        self.assertEqual(self.run_tool(self.d, "--apply")[0], 0)
        self.assertTrue(os.path.exists(self.d + "/documents/b.pdf"))
        self.assertEqual(self.run_tool(self.d, "--undo")[0], 0)
        self.assertEqual(self.read(self.d + "/a.jpg"), b"1")
        self.assertFalse(os.path.exists(self.d + "/.sa-organize.json"))

    def test_never_overwrites(self):
        os.mkdir(self.d + "/images")
        self.write("images/a.jpg", "old")
        self.write("a.jpg", "new")
        self.assertEqual(self.run_tool(self.d, "--apply")[0], 1)
        self.assertEqual((self.read(self.d + "/images/a.jpg"), self.read(self.d + "/a.jpg")), (b"old", b"new"))

if __name__ == "__main__":
    unittest.main()
