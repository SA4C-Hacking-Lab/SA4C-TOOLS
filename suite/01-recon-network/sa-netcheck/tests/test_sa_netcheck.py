import json, os, shutil, socket, ssl, subprocess, sys, tempfile, threading, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-netcheck")


class SaNetcheck(unittest.TestCase):
    """Uses only this machine; no internet needed."""

    def serve(self, context=None):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen()
        self.addCleanup(server.close)

        def loop():
            while True:
                try:
                    conn = server.accept()[0]
                    with conn:
                        if context:
                            context.wrap_socket(conn, server_side=True).close()
                except ssl.SSLError:
                    continue
                except OSError:
                    if server.fileno() < 0:
                        return

        threading.Thread(target=loop, daemon=True).start()
        return server.getsockname()[1]

    def run_tool(self, port, host="localhost", env=None):
        r = subprocess.run([sys.executable, TOOL, host, "--ip", "127.0.0.1", "--port", str(port),
                            "--timeout", "3", "--json"], capture_output=True, text=True, timeout=30,
                           env=dict(os.environ, **(env or {})))
        return r.returncode, {x["step"]: x["ok"] for x in json.loads(r.stdout)}

    def test_plain_server_fails_only_tls(self):
        code, ok = self.run_tool(self.serve())
        self.assertEqual(code, 1)
        self.assertEqual(ok, {"route": True, "internet": True, "dns": True, "server": True, "tls": False})

    def test_closed_port(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        ok = self.run_tool(port)[1]
        self.assertFalse(ok["internet"] or ok["server"])

    def test_bad_name(self):
        ok = self.run_tool(self.serve(), host="no-such-host.invalid")[1]
        self.assertFalse(ok["dns"])

    @unittest.skipUnless(shutil.which("openssl"), "openssl not installed")
    def test_all_pass(self):
        with tempfile.TemporaryDirectory() as d:
            crt, key = os.path.join(d, "c"), os.path.join(d, "k")
            subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
                            "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost",
                            "-keyout", key, "-out", crt], check=True, capture_output=True)
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(crt, key)
            code, ok = self.run_tool(self.serve(context), env={"SSL_CERT_FILE": crt})
            self.assertEqual((code, ok["tls"]), (0, True))

    def test_usage(self):
        r = subprocess.run([sys.executable, TOOL, "--port", "0"], capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
