import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-ipcalc")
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

    def test_v4(self):
        out = self.run_tool("192.168.1.10/24")[1].split()
        for v in ("192.168.1.0/24", "255.255.255.0", "192.168.1.255", "192.168.1.1", "192.168.1.254", "254"):
            self.assertIn(v, out)
        self.assertIn("usable     2", self.run_tool("10.0.0.0/31")[1])

    def test_contains_split_v6_errors(self):
        self.assertEqual(self.run_tool("10.0.0.0/8", "--contains", "10.2.3.4")[0], 0)
        self.assertEqual(self.run_tool("10.0.0.0/8", "--contains", "11.0.0.1")[0], 1)
        self.assertEqual(len(self.run_tool("192.168.1.0/24", "--split", "26")[1].split()), 4)
        self.assertIn("2001:db8::/64", self.run_tool("2001:db8::1/64")[1])
        for args in (["x"], ["10.0.0.0/8", "--split", "30"], ["10.0.0.0/24", "--split", "8"]):
            self.assertEqual(self.run_tool(*args)[0], 2, args)


if __name__ == "__main__":
    unittest.main()
