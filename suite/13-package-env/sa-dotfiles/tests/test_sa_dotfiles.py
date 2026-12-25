import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-dotfiles")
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

    def tool(self, *args):
        return self.run_tool(*args, env={"HOME": self.d + "/h", "SA_DOTFILES": self.d + "/store"})

    def test_add_link_conflict(self):
        os.mkdir(self.d + "/h")
        rc = self.write("h/.rc", "mine")
        self.assertEqual(self.tool("add", rc)[0], 0)
        self.assertTrue(os.path.islink(rc))
        self.assertEqual(self.read(rc), b"mine")
        self.assertEqual(self.tool("status")[0], 0)
        os.unlink(rc)
        self.write("h/.rc", "other")
        self.assertEqual(self.tool("link")[0], 1)
        self.assertEqual(self.read(rc), b"other")
        self.assertEqual(self.tool("link", "--backup")[0], 0)
        self.assertEqual((self.read(rc), self.read(rc + ".bak")), (b"mine", b"other"))

    def test_outside_home_refused(self):
        os.mkdir(self.d + "/h")
        p = self.write("out", "x")
        self.assertEqual(self.tool("add", p)[0], 2)
        self.assertFalse(os.path.islink(p))

if __name__ == "__main__":
    unittest.main()
