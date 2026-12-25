import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-split")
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

    def test_round_trip_and_damage(self):
        data = os.urandom(3_000_001)
        p = self.write("big", data)
        os.mkdir(self.d + "/o")
        self.assertIn("3 part(s)", self.run_tool("split", p, "--bytes", "1500000", "-d", self.d + "/o")[1])
        m = self.d + "/o/big.parts.json"
        self.assertEqual(self.run_tool("join", m)[0], 0)
        self.assertEqual(self.read(self.d + "/o/big"), data)
        self.write("o/big.0002", b"x")
        code, _, err = self.run_tool("join", m, "-o", self.d + "/j")
        self.assertEqual(code, 1)
        self.assertIn("damaged part: big.0002", err)
        self.assertFalse(os.path.exists(self.d + "/j"))

    def test_no_overwrite_and_unsafe_name(self):
        p = self.write("f", "abc")
        os.mkdir(self.d + "/o")
        self.write("o/f.0002", "keep")
        self.assertEqual(self.run_tool("split", p, "--bytes", "1", "-d", self.d + "/o")[0], 2)
        self.assertEqual(os.listdir(self.d + "/o"), ["f.0002"])
        m = self.write("m.json", json.dumps({"name": "../x", "sha256": "", "parts": []}))
        self.assertEqual(self.run_tool("join", m)[0], 1)

if __name__ == "__main__":
    unittest.main()
