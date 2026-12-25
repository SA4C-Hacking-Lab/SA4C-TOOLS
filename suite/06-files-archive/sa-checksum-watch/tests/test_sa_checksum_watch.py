import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-checksum-watch")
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

    def test_detects_all_changes(self):
        os.mkdir(self.d + "/w")
        a, b = self.write("w/a", "1"), self.write("w/b", "1")
        base = self.d + "/w/base.json"
        self.assertEqual(self.run_tool("init", base, self.d + "/w")[0], 0)
        self.assertEqual(self.run_tool("check", base)[0], 0)
        self.write("w/a", "2")
        os.unlink(b)
        self.write("w/c", "1")
        code, out, _ = self.run_tool("check", base)
        self.assertEqual(code, 1)
        for text in ("changed", "removed", "added", "3 change(s)"):
            self.assertIn(text, out)
        self.assertEqual(self.run_tool("init", base, a)[0], 2)

if __name__ == "__main__":
    unittest.main()
