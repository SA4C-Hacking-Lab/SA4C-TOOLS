import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-webhook")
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

    def test_receives_and_redacts(self):
        log = self.d + "/h.jsonl"
        p, url = start(self, "-p", "0", "-o", log, stream="stderr")
        req = urllib.request.Request(url + "hook", data=b'{"a":1}', headers={"Authorization": "Bearer abc", "X-Api-Key": "zzz"})
        self.assertEqual(urllib.request.urlopen(req, timeout=10).read(), b"ok\n")
        r = json.loads(p.stdout.readline())
        self.assertEqual((r["method"], r["path"], r["body"]), ("POST", "/hook", '{"a":1}'))
        saved = self.read(log).decode()
        self.assertNotIn("abc", saved)
        self.assertNotIn("zzz", saved)
        self.assertEqual(os.stat(log).st_mode & 0o777, 0o600)

if __name__ == "__main__":
    unittest.main()
