import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-logrotate")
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

    def test_rotate_keeps_history(self):
        p = self.write("a.log", "one")
        self.assertIn("would rotate", self.run_tool("-s", "0", p)[1])
        self.assertEqual(self.read(p), b"one")
        for text in ("one", "two", "three"):
            self.write("a.log", text)
            self.assertEqual(self.run_tool("-s", "0", "-k", "2", "--apply", p)[0], 0)
        self.assertEqual(self.read(p), b"")
        self.assertEqual([gzip.decompress(self.read(p + s)) for s in (".1.gz", ".2.gz")], [b"three", b"two"])
        self.assertFalse(os.path.exists(p + ".3.gz"))

    def test_small_and_symlink(self):
        p = self.write("a.log", "x")
        self.run_tool("--apply", p)
        self.assertEqual(self.read(p), b"x")
        os.symlink(p, p + "l")
        self.assertEqual(self.run_tool("-s", "0", "--apply", p + "l")[0], 2)
        self.assertEqual(self.read(p), b"x")

if __name__ == "__main__":
    unittest.main()
