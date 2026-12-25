import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-pyreq")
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

    def test_filters_and_maps(self):
        self.write("mine.py", "x=1")
        self.write("a.py", "import os, mine, yaml\nfrom PIL import Image\nfrom . import z\nimport requests.adapters\n")
        self.assertEqual(self.run_tool(self.d)[:2], (0, "Pillow\nPyYAML\nrequests\n"))

    def test_bad_file_and_no_overwrite(self):
        self.write("a.py", "def (")
        self.assertEqual(self.run_tool(self.d)[0], 1)
        out = self.write("req.txt", "keep")
        self.assertEqual(self.run_tool(self.d, "-o", out)[0], 2)
        self.assertEqual(self.read(out), b"keep")

if __name__ == "__main__":
    unittest.main()
