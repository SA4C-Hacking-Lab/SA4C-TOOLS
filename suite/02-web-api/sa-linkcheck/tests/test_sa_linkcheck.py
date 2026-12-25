import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-linkcheck")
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

    def test_folder(self):
        self.write("index.html", '<a href="a.html#ok">1</a><a href="a.html#no">2</a><img src="gone.png"><a href="/">3</a><a href="https://x.invalid">4</a><a href="../out">5</a>')
        self.write("a.html", '<p id="ok">')
        code, out, _ = self.run_tool(self.d)
        self.assertEqual(code, 1)
        self.assertIn("5 checked, 3 broken", out)
        for text in ("a.html#no", "gone.png", "../out"):
            self.assertIn(text, out)

    def test_url(self):
        pages = {"/": b'<a href="/b">b</a><a href="/missing">m</a><a href="http://other.invalid/">o</a>', "/b": b'<a href="/">h</a>'}

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200 if self.path in pages else 404)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(pages.get(self.path, b""))

            def log_message(self, *a):
                pass

        s = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        out = self.run_tool("http://127.0.0.1:%d/" % s.server_port)[1]
        self.assertIn("3 checked, 1 broken", out)
        self.assertIn("/missing (404)", out)

if __name__ == "__main__":
    unittest.main()
