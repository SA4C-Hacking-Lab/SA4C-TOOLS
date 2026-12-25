import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-tls")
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

    def serve(self, days):
        import ssl
        c, k = os.path.join(self.d, "c.pem"), os.path.join(self.d, "k.pem")
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", str(days), "-subj", "/CN=localhost",
                        "-addext", "subjectAltName=DNS:localhost", "-keyout", k, "-out", c], check=True, capture_output=True)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(c, k)
        s = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(s.close)

        def loop():
            while True:
                try:
                    conn = s.accept()[0]
                    ctx.wrap_socket(conn, server_side=True).close()
                except OSError:
                    if s.fileno() < 0:
                        return

        threading.Thread(target=loop, daemon=True).start()
        return c, "localhost:%d" % s.getsockname()[1]

    @unittest.skipUnless(shutil.which("openssl"), "openssl needed")
    def test_ok_expiring_untrusted(self):
        ca, host = self.serve(10)
        self.assertEqual(self.run_tool("--cafile", ca, "-w", "5", host)[0], 0)
        code, out, _ = self.run_tool("--cafile", ca, host)
        self.assertEqual(code, 1)
        self.assertIn("EXPIRING", out)
        self.assertEqual(self.run_tool(host)[0], 2)

    def test_bad_target(self):
        for bad in ("a:0", "a:x", "http://a", ""):
            self.assertEqual(self.run_tool(bad)[0], 2, bad)


if __name__ == "__main__":
    unittest.main()
