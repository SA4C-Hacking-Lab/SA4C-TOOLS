import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-units")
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

    def test_values(self):
        for args, want in ((("size", "1GiB", "MB"), "1073.741824 MB"), (("time", "90061"), "1d1h1m1s"), (("time", "1h30m"), "5400"), (("time", "0"), "0s")):
            self.assertEqual(self.run_tool(*args)[1].strip(), want)
        self.assertIn("hex 0xff", self.run_tool("base", "255")[1])
        for bad in (("size", "1XB", "MB"), ("time", "1x"), ("base", "zz")):
            self.assertEqual(self.run_tool(*bad)[0], 2)

if __name__ == "__main__":
    unittest.main()
