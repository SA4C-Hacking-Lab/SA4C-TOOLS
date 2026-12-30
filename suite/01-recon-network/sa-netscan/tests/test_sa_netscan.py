import csv, json, os, socket, subprocess, sys, tempfile, threading, time, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-netscan")


def run(*args):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, timeout=30)


class ListenerPort:
    """A throwaway TCP server on 127.0.0.1 for the tool to find."""

    def __init__(self, banner=None):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(5)
        self.port = self.sock.getsockname()[1]
        self.banner = banner
        self.stop = False
        self.thread = threading.Thread(target=self._serve, daemon=True)
        self.thread.start()

    def _serve(self):
        self.sock.settimeout(0.2)
        while not self.stop:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                continue
            try:
                if self.banner:
                    conn.sendall(self.banner)
            except OSError:
                pass
            conn.close()

    def close(self):
        self.stop = True
        self.thread.join(timeout=2)
        self.sock.close()


class ArgParsing(unittest.TestCase):
    def test_bad_cidr(self):
        r = run("10.0.0.0/99")
        self.assertEqual(r.returncode, 2)
        self.assertIn("bad CIDR", r.stderr)

    def test_cidr_too_big(self):
        r = run("10.0.0.0/8")
        self.assertEqual(r.returncode, 2)
        self.assertIn("limit", r.stderr)

    def test_bad_range_order(self):
        r = run("10.0.0.5-10.0.0.1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("end before start", r.stderr)

    def test_bad_port(self):
        r = run("127.0.0.1", "-p", "70000")
        self.assertEqual(r.returncode, 2)
        self.assertIn("bad port", r.stderr)

    def test_bad_port_range(self):
        r = run("127.0.0.1", "-p", "100-50")
        self.assertEqual(r.returncode, 2)

    def test_empty_targets(self):
        r = run("  ,  ")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no targets", r.stderr)

    def test_too_large_scan(self):
        r = run("10.0.0.0/23", "-p", "1-65535")
        self.assertEqual(r.returncode, 2)
        self.assertIn("too large", r.stderr)

    def test_bad_timeout(self):
        r = run("127.0.0.1", "--timeout", "0")
        self.assertEqual(r.returncode, 2)

    def test_version(self):
        r = run("--version")
        self.assertEqual(r.returncode, 0)
        self.assertIn("sa-netscan", r.stdout)


class LiveScan(unittest.TestCase):
    def test_finds_open_port_json(self):
        srv = ListenerPort()
        try:
            r = run("127.0.0.1", "-p", str(srv.port), "--json", "--timeout", "0.5")
            self.assertEqual(r.returncode, 0)
            data = json.loads(r.stdout)
            self.assertEqual(data["hosts"][0]["host"], "127.0.0.1")
            ports = [p["port"] for p in data["hosts"][0]["ports"]]
            self.assertIn(srv.port, ports)
        finally:
            srv.close()

    def test_closed_port_not_reported(self):
        # bind-and-close to get a port almost certainly free, then scan it
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        free_port = s.getsockname()[1]
        s.close()
        r = run("127.0.0.1", "-p", str(free_port), "--json", "--timeout", "0.3")
        data = json.loads(r.stdout)
        self.assertEqual(data["hosts"][0]["ports"], [])

    def test_banner_capture(self):
        srv = ListenerPort(banner=b"HELLO-BANNER\r\n")
        try:
            r = run("127.0.0.1", "-p", str(srv.port), "--banner", "--json", "--timeout", "0.5")
            data = json.loads(r.stdout)
            self.assertIn("HELLO-BANNER", data["hosts"][0]["ports"][0]["banner"])
        finally:
            srv.close()

    def test_open_only_filters_table(self):
        srv = ListenerPort()
        try:
            closed = socket.socket()
            closed.bind(("127.0.0.1", 0))
            closed_port = closed.getsockname()[1]
            closed.close()
            r = run("127.0.0.1,10.255.255.1", "-p", "%d,%d" % (srv.port, closed_port),
                    "--open-only", "--json", "--timeout", "0.3")
            data = json.loads(r.stdout)
            hosts = [h["host"] for h in data["hosts"]]
            self.assertNotIn("10.255.255.1", hosts)
        finally:
            srv.close()

    def test_csv_out(self):
        srv = ListenerPort()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "r.csv")
                r = run("127.0.0.1", "-p", str(srv.port), "--csv-out", out, "--timeout", "0.5")
                self.assertEqual(r.returncode, 0)
                with open(out) as f:
                    rows = list(csv.DictReader(f))
                self.assertEqual(rows[0]["host"], "127.0.0.1")
                self.assertEqual(rows[0]["port"], str(srv.port))
        finally:
            srv.close()

    def test_table_output_mentions_host(self):
        srv = ListenerPort()
        try:
            r = run("127.0.0.1", "-p", str(srv.port), "--timeout", "0.5")
            self.assertEqual(r.returncode, 0)
            self.assertIn("127.0.0.1", r.stdout)
            self.assertIn("%d/tcp open" % srv.port, r.stdout)
        finally:
            srv.close()

    def test_cidr_expansion_small(self):
        r = run("127.0.0.0/30", "-p", "1", "--timeout", "0.2", "--json")
        data = json.loads(r.stdout)
        self.assertEqual(data["targets"], 2)  # /30 host range excludes network+broadcast


if __name__ == "__main__":
    unittest.main()
