import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-dex-count")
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

    def dex(self, m, f, c):
        b = bytearray(0x70)
        b[:8] = b"dex\n035\0"
        for off, v in ((0x50, f), (0x58, m), (0x60, c)):
            struct.pack_into("<I", b, off, v)
        return bytes(b)

    def test_multidex(self):
        p = os.path.join(self.d, "a.apk")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("classes.dex", self.dex(10, 20, 3))
            z.writestr("classes2.dex", self.dex(5, 1, 1))
            z.writestr("x/classes.dex", b"junk")
        out = self.run_tool(p)[1].splitlines()
        self.assertEqual(out[1].split(), ["classes.dex", "10", "20", "3"])
        self.assertEqual(out[3].split()[:4], ["total", "15", "21", "4"])

    def test_bad(self):
        self.assertEqual(self.run_tool(self.write("a.dex", "nope"))[0], 2)

if __name__ == "__main__":
    unittest.main()
