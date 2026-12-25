import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-quota")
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

    def test_states(self):
        self.write("f", bytes(900))
        self.assertTrue(self.run_tool(self.d + "=1K")[1].startswith("warn"))
        self.assertEqual(self.run_tool(self.d + "=800")[0], 1)
        self.assertTrue(self.run_tool(self.d + "=1M")[1].startswith("ok"))
        for bad in (self.d + "=x", self.d + "=0", "nothing"):
            self.assertEqual(self.run_tool(bad)[0], 2)

if __name__ == "__main__":
    unittest.main()
