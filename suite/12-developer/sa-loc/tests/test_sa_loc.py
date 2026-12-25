import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-loc")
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

    def test_counts(self):
        self.write("a.py", "#!/bin/python\n# c\n\nx = 1  # t\n")
        self.write("b.js", "/* a\n b */\ncode();\n// c\n")
        d = json.loads(self.run_tool(self.d, "--json")[1])
        self.assertEqual(d["Python"], {"files": 1, "code": 2, "comment": 1, "blank": 1})
        self.assertEqual(d["JavaScript"], {"files": 1, "code": 1, "comment": 3, "blank": 0})
        self.assertEqual(self.run_tool(self.d + "/no")[0], 2)

if __name__ == "__main__":
    unittest.main()
