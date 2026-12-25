import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-passgen")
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

    def test_shape(self):
        words = self.run_tool("-l", "12", "-c", "50", "--clear")[1].split()
        self.assertEqual((len(words), len(set(words))), (50, 50))
        for w in words:
            self.assertEqual(len(w), 12)
            self.assertFalse(set(w) & set("Il1O0o"))
            self.assertTrue(any(c.islower() for c in w) and any(c.isupper() for c in w) and any(c.isdigit() for c in w) and not w.isalnum())
        self.assertTrue(self.run_tool("--no-symbols")[1].strip().isalnum())
        self.assertEqual(self.run_tool("-l", "4")[0], 2)

if __name__ == "__main__":
    unittest.main()
