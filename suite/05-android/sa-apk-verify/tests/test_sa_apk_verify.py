import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-apk-verify")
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

    def apk(self):
        p = os.path.join(self.d, "a.apk")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("AndroidManifest.xml", "x")
        return p

    def test_unverified_and_checksum(self):
        p = self.apk()
        code, out, _ = self.run_tool(p, env={"PATH": self.d})
        self.assertEqual(code, 3)
        self.assertIn("NOT VERIFIED", out)
        self.assertEqual(self.run_tool(p, "--sha256", "0" * 64)[0], 1)
        self.assertIn("checksum: match", self.run_tool(p, "--sha256", hashlib.sha256(self.read(p)).hexdigest().upper(), env={"PATH": self.d})[1])

    def test_uses_apksigner_result(self):
        fake = self.write("apksigner", "#!/bin/sh\nexit 1\n")
        os.chmod(fake, 0o755)
        self.assertEqual(self.run_tool(self.apk(), env={"PATH": self.d})[0], 1)
        self.assertEqual(self.run_tool(self.write("no", "x"))[0], 2)

if __name__ == "__main__":
    unittest.main()
