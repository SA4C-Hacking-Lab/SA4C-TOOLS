import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-ps")


class SaPs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.fake(10, "server (x) y", 2000, 500, "server\0--token=abc")
        self.fake(20, "shell", 9000, 100, "sh")
        os.mkdir(os.path.join(self.d, "30"))  # vanished process

    def tearDown(self):
        self.tmp.cleanup()

    def fake(self, pid, name, rss, ticks, cmd):
        base = os.path.join(self.d, str(pid))
        os.mkdir(base)
        stat = "%d (%s) S 1 %s %d 0\n" % (pid, name, " ".join(["0"] * 9), ticks)
        for fname, text in (("stat", stat), ("status", "VmRSS:\t%d kB\n" % rss), ("cmdline", cmd)):
            with open(os.path.join(base, fname), "w") as f:
                f.write(text)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True,
                              env=dict(os.environ, SA_PS_PROC=self.d))

    def pids(self, *args):
        return [r["pid"] for r in json.loads(self.run_tool("--json", *args).stdout)]

    def test_sorting(self):
        self.assertEqual(self.pids(), [20, 10])
        self.assertEqual(self.pids("-s", "cpu"), [10, 20])
        self.assertEqual(self.pids("-s", "pid", "-n", "1"), [10])

    def test_parsing_and_search(self):
        row = json.loads(self.run_tool("--json", "SERVER").stdout)[0]
        self.assertEqual((row["name"], row["ppid"], row["rss"]), ("server (x) y", 1, 2048000))
        self.assertEqual(self.run_tool("nothing").returncode, 1)

    def test_command_hidden_by_default(self):
        self.assertNotIn("token", self.run_tool().stdout + self.run_tool("--json").stdout)
        self.assertIn("token=abc", self.run_tool("--full").stdout)

    def test_live(self):
        r = subprocess.run([sys.executable, TOOL, "--json"], capture_output=True, text=True)
        self.assertIn(os.getpid(), [x["pid"] for x in json.loads(r.stdout)])


if __name__ == "__main__":
    unittest.main()
