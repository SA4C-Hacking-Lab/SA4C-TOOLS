import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-testrun")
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

    def test_detect_and_run(self):
        os.mkdir(os.path.join(self.d, "tests"))
        self.write("tests/test_a.py", "import unittest\nclass A(unittest.TestCase):\n    def test_a(self):\n        self.fail()\n")
        code, out, _ = self.run_tool(self.d, "-n")
        self.assertEqual(code, 0)
        self.assertIn("[python]", out)
        self.assertNotEqual(self.run_tool(self.d)[0], 0)

    def test_nothing_and_multiple(self):
        self.assertEqual(self.run_tool(self.d)[0], 2)
        self.write("go.mod", "module x")
        self.write("Makefile", "test:\n\t@true\n")
        self.assertIn("also found: make", self.run_tool(self.d, "-n")[1])
        self.assertIn("[make]", self.run_tool(self.d, "-n", "--type", "make")[1])

if __name__ == "__main__":
    unittest.main()
