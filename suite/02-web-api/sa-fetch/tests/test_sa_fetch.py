import hashlib, http.server, json, os, subprocess, sys, tempfile, threading, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-fetch")
DATA = os.urandom(200000)
SHA = hashlib.sha256(DATA).hexdigest()


class Handler(http.server.BaseHTTPRequestHandler):
    cut_once = False
    seen = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        cls = type(self)
        cls.seen.append(self.headers.get("Range"))
        if self.path == "/missing":
            return self.send_error(404)
        if self.path == "/ftp":
            self.send_response(302)
            self.send_header("Location", "ftp://example.invalid/f")
            return self.end_headers()
        start = 0
        wanted = self.headers.get("Range")
        if wanted and self.headers.get("If-Range", '"v1"') == '"v1"':
            start = int(wanted[6:-1])
        self.send_response(206 if start else 200)
        if start:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, len(DATA) - 1, len(DATA)))
        self.send_header("Content-Length", str(len(DATA) - start))
        self.send_header("ETag", '"v1"')
        self.end_headers()
        if cls.cut_once:
            cls.cut_once = False
            self.wfile.write(DATA[start:start + 70000])
        else:
            self.wfile.write(DATA[start:])


class SaFetch(unittest.TestCase):
    def setUp(self):
        Handler.cut_once, Handler.seen = False, []
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = "http://127.0.0.1:%d" % server.server_port
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def run_tool(self, path, *args):
        env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
        return subprocess.run([sys.executable, TOOL, self.base + path, *args], cwd=self.d, env=env,
                              capture_output=True, text=True, timeout=30)

    def read(self, name):
        with open(os.path.join(self.d, name), "rb") as f:
            return f.read()

    def put(self, name, data):
        with open(os.path.join(self.d, name), "wb") as f:
            f.write(data)

    def meta(self, validator):
        self.put("f.part.meta", json.dumps({"url": self.base + "/f", "validator": validator}).encode())

    def test_download_and_verify(self):
        r = self.run_tool("/f", "--sha256", SHA)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.read("f"), DATA)
        self.assertEqual(os.listdir(self.d), ["f"])

    def test_resume_after_cut(self):
        Handler.cut_once = True
        self.assertEqual(self.run_tool("/f").returncode, 0)
        self.assertEqual(self.read("f"), DATA)
        self.assertEqual(Handler.seen, [None, "bytes=70000-"])

    def test_changed_file_restarts(self):
        self.put("f.part", b"old" * 100)
        self.meta('"v0"')
        self.assertEqual(self.run_tool("/f").returncode, 0)
        self.assertEqual(self.read("f"), DATA)

    def test_unknown_partial_not_trusted(self):
        self.put("f.part", b"junk")
        self.run_tool("/f")
        self.assertEqual((Handler.seen, self.read("f")), ([None], DATA))

    def test_bad_checksum(self):
        self.assertEqual(self.run_tool("/f", "--sha256", "0" * 64).returncode, 1)
        self.assertEqual(os.listdir(self.d), [])

    def test_no_overwrite(self):
        self.put("f", b"keep")
        self.assertEqual(self.run_tool("/f").returncode, 1)
        self.assertEqual(self.read("f"), b"keep")

    def test_errors(self):
        self.assertEqual(self.run_tool("/missing").returncode, 1)
        self.assertEqual(Handler.seen, [None])
        self.assertIn("refusing", self.run_tool("/ftp").stderr)
        self.assertEqual(self.run_tool("/f", "--sha256", "abc").returncode, 2)
        self.assertEqual(self.run_tool("/").returncode, 1)


if __name__ == "__main__":
    unittest.main()
