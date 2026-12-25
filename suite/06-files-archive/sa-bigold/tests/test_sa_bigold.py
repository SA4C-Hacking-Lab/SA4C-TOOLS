import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-bigold")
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

    def test_filters(self):
        old = self.write("old", bytes(2 << 20))
        self.write("new", bytes(2 << 20))
        os.utime(self.write("small", "x"), (0, 0))
        os.utime(old, (0, 0))
        out = self.run_tool(self.d, "-s", "1", "-d", "30")[1]
        self.assertIn("old", out)
        self.assertIn("1 file(s)", out)
        self.assertTrue(os.path.exists(old))
        self.assertEqual(self.run_tool(self.d + "/no")[0], 2)

if __name__ == "__main__":
    unittest.main()
