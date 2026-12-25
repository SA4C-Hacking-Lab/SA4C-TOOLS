import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-onchange")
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

    def test_runs_on_change(self):
        w = self.write("w.txt", "a")
        p = subprocess.Popen([PY, "-B", TOOL, "-n", "0.1", "-c", "1", w, "--", PY, "-c", "print('ran')"],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(p.kill)
        self.assertIn("watching", p.stderr.readline())
        self.write("w.txt", "changed")
        self.assertEqual(p.communicate(timeout=20)[0], "ran\n")

    def test_initial_and_errors(self):
        self.assertIn("ran", self.run_tool("--initial", "-c", "1", self.d, "--", "echo", "ran")[1])
        self.assertEqual(self.run_tool(self.d + "/no", "--", "true")[0], 2)
        self.assertEqual(self.run_tool(self.d)[0], 2)

if __name__ == "__main__":
    unittest.main()
