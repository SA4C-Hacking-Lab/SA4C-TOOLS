import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-pkg-size")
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

    def test_sorted_and_installed_only(self):
        p = self.write("status", "Package: a\nStatus: install ok installed\nInstalled-Size: 10\n\nPackage: b\nStatus: install ok installed\nInstalled-Size: 2048\n\nPackage: c\nStatus: deinstall ok config-files\nInstalled-Size: 99\n")
        out = self.run_tool("--status", p)[1].splitlines()
        self.assertEqual([l.split()[-1] for l in out[:2]], ["b", "a"])
        self.assertIn("2 packages", out[2])
        self.assertEqual(self.run_tool("--status", p, "c")[0], 1)
        self.assertEqual(self.run_tool("--status", p + "x")[0], 2)

if __name__ == "__main__":
    unittest.main()
