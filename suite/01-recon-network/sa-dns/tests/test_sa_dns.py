import json, os, socket, struct, subprocess, sys, threading, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-dns")


class SaDns(unittest.TestCase):
    """A fake DNS server on this machine; no internet needed."""

    def serve(self, rdata=b"", rtype=1, rcode=0, raw=None, truncate=False):
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.bind(("127.0.0.1", 0))
        port = udp.getsockname()[1]
        tcp = socket.socket()
        tcp.bind(("127.0.0.1", port))
        tcp.listen()

        def reply(q, cut):
            if raw is not None:
                return q[:2] + raw
            count = 1 if rdata and not cut else 0
            head = q[:2] + struct.pack("!5H", 0x8180 | rcode | (0x0200 if cut else 0), 1, count, 0, 0)
            answer = b"\xc0\x0c" + struct.pack("!HHIH", rtype, 1, 60, len(rdata)) + rdata
            return head + q[12:] + (answer if count else b"")

        def udp_loop():
            try:
                while True:
                    q, who = udp.recvfrom(512)
                    udp.sendto(reply(q, truncate), who)
            except OSError:
                pass

        def tcp_loop():
            try:
                while True:
                    conn = tcp.accept()[0]
                    with conn:
                        data = reply(conn.recv(514)[2:], False)
                        conn.sendall(struct.pack("!H", len(data)) + data)
            except OSError:
                pass

        for loop, sock in ((udp_loop, udp), (tcp_loop, tcp)):
            threading.Thread(target=loop, daemon=True).start()
            self.addCleanup(sock.close)
        return str(port)

    def run_tool(self, port, *args):
        r = subprocess.run([sys.executable, TOOL, *args, "-s", "127.0.0.1", "--port", port, "--json",
                            "--timeout", "2"], capture_output=True, text=True, timeout=20)
        return r.returncode, json.loads(r.stdout)[0]

    def test_a(self):
        code, r = self.run_tool(self.serve(bytes([10, 0, 0, 1])), "example.com")
        self.assertEqual((code, r["records"][0]["value"], r["records"][0]["name"]), (0, "10.0.0.1", "example.com"))

    def test_mx_and_txt(self):
        r = self.run_tool(self.serve(struct.pack("!H", 5) + b"\x02mx\xc0\x0c", 15), "a.test", "mx")[1]
        self.assertEqual(r["records"][0]["value"], "5 mx.a.test")
        r = self.run_tool(self.serve(b"\x03a\x1bb\x01c", 16), "a.test", "TXT")[1]
        self.assertEqual(r["records"][0]["value"], "a\\x1bbc")

    def test_reverse(self):
        r = self.run_tool(self.serve(b"\x04host\x00", 12), "192.0.2.1")[1]
        self.assertEqual(r["records"][0]["name"], "1.2.0.192.in-addr.arpa")

    def test_tcp_fallback(self):
        self.assertEqual(self.run_tool(self.serve(bytes(4), truncate=True), "a.test")[0], 0)

    def test_nxdomain(self):
        code, r = self.run_tool(self.serve(rcode=3), "no.test")
        self.assertEqual((code, r["status"]), (1, "NXDOMAIN"))

    def test_malformed(self):
        loop = struct.pack("!5H", 0x8180, 1, 1, 0, 0) + b"\x01a\x00\x00\x01\x00\x01\xc0\x13"
        for bad in (b"", b"\x81\x80", loop):
            code, r = self.run_tool(self.serve(raw=bad), "a")
            self.assertEqual((code, r["records"]), (1, []), bad)

    def test_usage(self):
        r = subprocess.run([sys.executable, TOOL, "a.test", "-s", "not-ip"], capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
