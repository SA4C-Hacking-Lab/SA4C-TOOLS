import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-mock")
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

    def test_routes(self):
        p = self.write("a.json", '{"users":[{"id":1,"n":"ক"}],"POST /login":{"ok":true}}')
        self.assertIn("GET /users/1", self.run_tool(p, "--list")[1])
        s = subprocess.Popen([PY, "-B", TOOL, p, "-p", "0"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.addCleanup(s.wait)
        self.addCleanup(s.stdout.close)
        self.addCleanup(s.kill)
        url = s.stdout.readline().split()[0]
        self.assertEqual(json.load(urllib.request.urlopen(url + "users/1", timeout=10))["n"], "ক")
        self.assertEqual(json.load(urllib.request.urlopen(url + "login", data=b"{}", timeout=10)), {"ok": True})
        with self.assertRaises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(url + "login", timeout=10)
        self.assertEqual(e.exception.code, 404)
        e.exception.close()

    def test_bad_json(self):
        self.assertEqual(self.run_tool(self.write("a", "[1]"))[0], 2)
        self.assertEqual(self.run_tool(self.write("b", "{"))[0], 2)

if __name__ == "__main__":
    unittest.main()
