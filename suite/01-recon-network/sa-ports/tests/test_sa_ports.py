import json, os, socket, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-ports")
HEAD = "sl local rem st a b c d e inode\n"


class SaPorts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        os.mkdir(os.path.join(self.d, "net"))

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, *lines):
        with open(os.path.join(self.d, "net", name), "w") as f:
            f.write(HEAD + "".join(l + "\n" for l in lines))

    def run_tool(self, *args, proc=None):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True,
                              env=dict(os.environ, SA_PORTS_PROC=proc or self.d))

    def test_parses_listeners_only(self):
        self.put("tcp", "0: 0100007F:1F90 0:0 0A 0 0 0 0 0 111", "1: 0100007F:0050 0:0 01 0 0 0 0 0 112", "bad")
        self.put("tcp6", "0: 00000000000000000000000001000000:0016 0:0 0A 0 0 0 0 0 113")
        self.put("udp")
        self.put("udp6")
        r = self.run_tool("--json")
        self.assertEqual(r.returncode, 0)
        rows = json.loads(r.stdout)["ports"]
        self.assertEqual([(x["address"], x["port"]) for x in rows], [("::1", 22), ("127.0.0.1", 8080)])

    def test_denied(self):
        r = self.run_tool()
        self.assertEqual(r.returncode, 2)
        self.assertIn("--probe", r.stderr)

    def test_partial(self):
        self.put("tcp")
        self.assertEqual(self.run_tool().returncode, 2)

    def test_probe_and_live(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            s.listen()
            port = s.getsockname()[1]
            self.assertEqual(json.loads(self.run_tool("--probe", str(port), "--json").stdout)["open"], [port])
            if os.path.exists("/proc/net/tcp"):
                rows = json.loads(self.run_tool("--json", proc="/proc").stdout)["ports"]
                mine = [x for x in rows if x["port"] == port]
                self.assertTrue(mine and mine[0]["process"].startswith(str(os.getpid()) + "/"))
        self.assertEqual(json.loads(self.run_tool("--probe", str(port), "--json").stdout)["open"], [])

    def test_bad_range(self):
        for bad in ("0", "9-1", "70000", "x"):
            self.assertEqual(self.run_tool("--probe", bad).returncode, 2, bad)


if __name__ == "__main__":
    unittest.main()
