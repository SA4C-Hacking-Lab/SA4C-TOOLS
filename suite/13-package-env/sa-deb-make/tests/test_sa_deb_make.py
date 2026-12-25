import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-deb-make")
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

    @unittest.skipUnless(shutil.which("dpkg-deb"), "dpkg-deb needed")
    def test_build_and_guards(self):
        src = os.path.join(self.d, "src")
        os.makedirs(src + "/bin")
        self.write("src/bin/hi", "#!/bin/sh\n")
        args = (src, "--name", "hi-tool", "--ver", "1.0", "-o", self.d)
        self.assertEqual(self.run_tool(*args)[0], 0)
        deb = os.path.join(self.d, "hi-tool_1.0_all.deb")
        out = subprocess.run(["dpkg-deb", "-c", deb], capture_output=True, text=True).stdout
        self.assertIn("files/usr/bin/hi", out)
        self.assertEqual(self.run_tool(*args)[0], 2)
        self.assertEqual(self.run_tool(src, "--name", "../x", "--ver", "1")[0], 2)
        self.assertEqual(self.run_tool(*args, "--description", "a\nDepends: x")[0], 2)

if __name__ == "__main__":
    unittest.main()
