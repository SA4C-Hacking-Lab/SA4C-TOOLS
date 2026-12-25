import json, os, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-encrypt")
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

    @unittest.skipUnless(shutil.which("gpg"), "gpg needed")
    def test_round_trip_wrong_password_and_tamper(self):
        data = os.urandom(5000)
        p = self.write("a", data)
        pw, bad = self.write("pw", "correct horse\n"), self.write("bad", "wrong horse!\n")
        self.assertEqual(self.run_tool("enc", p, "--password-file", pw)[0], 0)
        out = self.d + "/out"
        self.assertEqual(self.run_tool("dec", p + ".gpg", "-o", out, "--password-file", bad)[0], 1)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(self.run_tool("dec", p + ".gpg", "-o", out, "--password-file", pw)[0], 0)
        self.assertEqual(self.read(out), data)
        self.assertEqual(self.run_tool("dec", p + ".gpg", "-o", out, "--password-file", pw)[0], 2)
        blob = bytearray(self.read(p + ".gpg"))
        blob[-100] ^= 1
        self.write("t.gpg", bytes(blob))
        self.assertEqual(self.run_tool("dec", self.d + "/t.gpg", "--password-file", pw)[0], 1)
        self.assertFalse(os.path.exists(self.d + "/t"))

    def test_short_password(self):
        p = self.write("a", "x")
        self.assertEqual(self.run_tool("enc", p, "--password-file", self.write("s", "abc\n"))[0], 1)

if __name__ == "__main__":
    unittest.main()
