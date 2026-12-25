import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-httpstat")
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

    def test_timings_and_status(self):
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(404 if self.path == "/no" else 200)
                self.send_header("Content-Length", "5")
                self.end_headers()
                self.wfile.write(b"hello")

            def log_message(self, *a):
                pass

        s = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        url = "http://127.0.0.1:%d" % s.server_port
        rc, out, _ = self.run_tool("--json", url)
        r = json.loads(out)
        self.assertEqual((rc, r["status"], r["bytes"]), (0, 200, 5))
        self.assertGreaterEqual(r["total_ms"], r["wait_ms"])
        self.assertEqual(self.run_tool(url + "/no")[0], 1)

    def test_bad_url(self):
        for bad in ("ftp://x", "http://u:p@x", "http://x/a b", "http://127.0.0.1:1"):
            self.assertEqual(self.run_tool(bad)[0], 2, bad)


if __name__ == "__main__":
    unittest.main()
