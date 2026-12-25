import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-path-doctor")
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

    def test_problems_and_shadow(self):
        a, b = os.path.join(self.d, "a"), os.path.join(self.d, "b")
        for d in (a, b):
            os.mkdir(d)
            os.chmod(self.write(d + "/cmd", "x"), 0o755)
        env = {"PATH": ":".join([a, b, a, self.d + "/no", "."])}
        code, out, _ = self.run_tool(env=env)
        self.assertEqual(code, 1)
        for text in ("duplicate", "missing", "relative"):
            self.assertIn(text, out)
        out = self.run_tool("cmd", env=env)[1].splitlines()
        self.assertEqual(out[:2], ["runs     %s/cmd" % a, "shadowed %s/cmd" % b])
        self.assertEqual(self.run_tool("none", env=env)[0], 1)

if __name__ == "__main__":
    unittest.main()
