import http.server, json, os, subprocess, sys, tempfile, threading, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-api")


class Echo(http.server.BaseHTTPRequestHandler):
    seen = []

    def log_message(self, *args):
        pass

    def answer(self):
        type(self).seen.append(self.path)
        size = int(self.headers.get("Content-Length") or 0)
        body = json.dumps({"method": self.command, "body": self.rfile.read(size).decode(),
                           "type": self.headers.get("Content-Type"), "token": self.headers.get("X-Token")}).encode()
        self.send_response({"/missing": 404, "/move": 302}.get(self.path, 200))
        if self.path == "/move":
            self.send_header("Location", "/target")
        self.send_header("Set-Cookie", "session=hidden")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = do_DELETE = answer


class SaApi(unittest.TestCase):
    def setUp(self):
        Echo.seen = []
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Echo)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = "http://127.0.0.1:%d" % server.server_port
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def run_tool(self, *args, extra=None):
        env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
        env.update(extra or {})
        return subprocess.run([sys.executable, TOOL, *args], cwd=self.d, env=env,
                              capture_output=True, text=True, timeout=30)

    def collection(self, *requests):
        with open(os.path.join(self.d, "c.json"), "w") as f:
            json.dump({"base": self.base, "requests": list(requests)}, f)

    def test_get_and_json_post(self):
        self.assertEqual(json.loads(self.run_tool(self.base + "/a").stdout)["method"], "GET")
        out = json.loads(self.run_tool(self.base + "/a", "-j", '{"x":1}').stdout)
        self.assertEqual((out["method"], out["type"], out["body"]), ("POST", "application/json", '{"x":1}'))

    def test_status_and_redirect(self):
        self.assertEqual(self.run_tool(self.base + "/missing").returncode, 1)
        r = self.run_tool(self.base + "/move", "-i")
        self.assertIn("HTTP 302", r.stderr)
        self.assertEqual(Echo.seen, ["/missing", "/move"])
        self.assertNotIn("session=hidden", r.stdout)

    def test_collection(self):
        self.collection({"name": "ok", "path": "/a", "headers": {"X-Token": "${SA_API_TOKEN}"}},
                        {"name": "gone", "path": "/missing", "expect": 404})
        r = self.run_tool("--run", "c.json", extra={"SA_API_TOKEN": "s3cret"})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("2 passed, 0 failed", r.stdout)
        self.assertNotIn("s3cret", r.stdout + r.stderr)

    def test_other_variables_never_sent(self):
        self.collection({"path": "/a?k=${HOME}"})
        r = self.run_tool("--run", "c.json")
        self.assertEqual((r.returncode, Echo.seen), (1, []))

    def test_bad_input(self):
        self.assertEqual(self.run_tool("file:///etc/passwd").returncode, 1)
        self.assertEqual(self.run_tool(self.base, "-j", "{bad").returncode, 2)
        self.assertEqual(self.run_tool(self.base, "-H", "novalue").returncode, 2)
        self.assertEqual(self.run_tool().returncode, 2)
        self.assertEqual(Echo.seen, [])


if __name__ == "__main__":
    unittest.main()
