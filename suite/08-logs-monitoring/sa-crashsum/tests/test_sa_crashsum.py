import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-crashsum")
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

    def test_groups(self):
        java = "E AndroidRuntime: java.lang.NullPointerException: x\nE AndroidRuntime: \tat a.B.c(B.java:1)\n"
        py = 'Traceback (most recent call last):\n  File "/x/m.py", line 3, in f\n    g()\nValueError: bad 1\n'
        out = self.run_tool(data=java + "noise\n" + java + py)[1]
        for text in ("2x java.lang.NullPointerException", "at a.B.c", "1x ValueError", "at m.py:f", "3 crash(es), 2 kind(s)"):
            self.assertIn(text, out)

if __name__ == "__main__":
    unittest.main()
