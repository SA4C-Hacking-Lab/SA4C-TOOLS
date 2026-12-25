import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-html-lint")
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

    def test_problems(self):
        p = self.write("a.html", '<html><body><img src=x><input id=a><div id=a></span><a href=y></a></body></html>')
        code, out, _ = self.run_tool(p)
        self.assertEqual(code, 1)
        for text in ("no lang", "no alt", "duplicate id", "</span> has no opening", "<div> is never closed", "<a> has no text", "<input> has no label", "doctype", "title", "viewport"):
            self.assertIn(text, out)

    def test_clean(self):
        p = self.write("a.html", '<!doctype html><html lang="bn"><head><meta name="viewport" content="x"><title>t</title></head><body><p>a<br/><label for=i>n</label><input id=i><label><input></label><a href=/><img src=x alt="home"></a></body></html>')
        self.assertEqual(self.run_tool(p)[:2], (0, ""))
        self.assertEqual(self.run_tool(p + "x")[0], 2)

if __name__ == "__main__":
    unittest.main()
