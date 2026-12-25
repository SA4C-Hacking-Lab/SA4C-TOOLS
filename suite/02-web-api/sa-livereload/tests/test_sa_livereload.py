import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-livereload")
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

    def test_serves_injects_and_protects(self):
        self.write("index.html", "<body>hi</body>")
        self.write(".env", "SECRET")
        p = subprocess.Popen([PY, "-B", TOOL, self.d, "-p", "0"], stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.wait)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.kill)
        url = p.stdout.readline().split()[0]
        get = lambda path: urllib.request.urlopen(url + path, timeout=10).read()
        page = get("")
        self.assertIn(b"__sa_version", page)
        self.assertTrue(page.endswith(b"</body>"))
        before = get("__sa_version")
        self.write("new.txt", "x")
        self.assertNotEqual(before, get("__sa_version"))
        for bad in (".env", "%2e%2e/%2e%2e/etc/passwd"):
            with self.assertRaises(urllib.error.HTTPError) as e:
                get(bad)
            e.exception.close()
        with self.assertRaises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(urllib.request.Request(url, headers={"Host": "evil.example"}), timeout=10)
        e.exception.close()

    def test_bad_folder(self):
        self.assertEqual(self.run_tool(self.d + "/no")[0], 2)

if __name__ == "__main__":
    unittest.main()
