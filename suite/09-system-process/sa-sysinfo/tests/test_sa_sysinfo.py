import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-sysinfo")


class SaSysinfo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        with open(os.path.join(self.d, name), "w") as f:
            f.write(text)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True,
                              env=dict(os.environ, SA_SYSINFO_PROC=self.d, HOME=self.d))

    def test_parses(self):
        self.put("meminfo", "MemTotal: 2048 kB\nMemAvailable: 1024 kB\n")
        self.put("cpuinfo", "processor : 0\nHardware : TestSoC\n")
        self.put("uptime", "90061.5 1.0\n")
        data = json.loads(self.run_tool("--json").stdout)
        self.assertEqual(data["memory"]["total"], 2048 * 1024)
        self.assertEqual(data["cpu"], "TestSoC")
        self.assertIn("1d 1h 1m", self.run_tool().stdout)

    def test_restricted_proc(self):
        r = self.run_tool()
        self.assertEqual(r.returncode, 0)
        self.assertIn("unavailable", r.stdout)

    def test_garbage(self):
        self.put("meminfo", "nonsense\nMemTotal: x\n")
        self.put("loadavg", "")
        self.assertEqual(self.run_tool().returncode, 0)

    def test_bad_path(self):
        self.assertEqual(self.run_tool(os.path.join(self.d, "no")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
