import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-jwt")
PY = sys.executable


def start(case, *args, stream="stdout"):
    p = subprocess.Popen([PY, "-B", TOOL, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    case.addCleanup(p.wait)
    case.addCleanup(p.stdout.close)
    case.addCleanup(p.stderr.close)
    case.addCleanup(p.kill)
    return p, getattr(p, stream).readline().split()[0]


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

    def token(self, body):
        enc = lambda v: base64.urlsafe_b64encode(json.dumps(v).encode()).decode().rstrip("=")
        return "%s.%s.sig" % (enc({"alg": "HS256"}), enc(body))

    def test_states(self):
        code, out, _ = self.run_tool(data=self.token({"exp": 1}))
        self.assertEqual(code, 1)
        self.assertIn("EXPIRED", out)
        self.assertIn("1970-01-01", out)
        code, out, _ = self.run_tool(self.token({"exp": 4102444800}))
        self.assertEqual(code, 0)
        self.assertIn("signature NOT verified", out)
        for bad in ("a.b", "!!.??.x", "a.b.c.d.e"):
            self.assertEqual(self.run_tool(bad)[0], 2)

if __name__ == "__main__":
    unittest.main()
