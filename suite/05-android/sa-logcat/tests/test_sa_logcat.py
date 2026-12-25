import os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-logcat")
LOG = """--------- beginning of main
12-17 10:00:00.001  100  101 I ActivityManager: start proc com.example
12-17 10:00:00.002  200  201 D MyApp: debug detail
12-17 10:00:00.003  200  201 W MyApp: slow frame
12-17 10:00:00.004  200  202 E MyApp: \x1b[31mfailed\x1b[0m to load বাংলা
12-17 10:00:00.005  300  301 F libc    : Fatal signal 11
"""


class SaLogcat(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.log = os.path.join(self.d, "saved.log")
        with open(self.log, "w", encoding="utf-8") as f:
            f.write(LOG)

    def fake_logcat(self, body):
        path = os.path.join(self.d, "fakelogcat")
        with open(path, "w") as f:
            f.write("#!%s\n%s" % (sys.executable, body))
        os.chmod(path, 0o755)
        return path

    def run_tool(self, *args, env=None):
        full = dict(os.environ, PYTHONIOENCODING="utf-8", PATH=self.d + os.pathsep + "/nonexistent", **(env or {}))
        r = subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, env=full, timeout=30,
                           encoding="utf-8")
        return r.returncode, r.stdout, r.stderr

    def test_filters_on_saved_file(self):
        tags = lambda *a: [l.split()[5] for l in self.run_tool(self.log, *a)[1].splitlines()]
        self.assertEqual(tags(), ["ActivityManager:", "MyApp:", "MyApp:", "MyApp:", "libc"])
        self.assertEqual(len(tags("-p", "w")), 3)
        self.assertEqual(tags("-t", "myapp", "-p", "E"), ["MyApp:"])
        self.assertEqual(len(tags("--pid", "200")), 3)
        self.assertEqual(len(tags("-g", "SLOW")), 1)
        self.assertEqual(len(tags("-n", "2")), 2)

    def test_escape_codes_removed_and_unicode_kept(self):
        out = self.run_tool(self.log, "-p", "E")[1]
        self.assertNotIn("\x1b", out)
        self.assertIn("বাংলা", out)

    def test_live_uses_logcat_and_is_read_only(self):
        marker = os.path.join(self.d, "args")
        fake = self.fake_logcat("import sys\nopen(%r, 'w').write(' '.join(sys.argv[1:]))\nprint(%r)\n" % (marker, LOG.split("\n")[1]))
        code, out, _ = self.run_tool("-p", "I", env={"SA_LOGCAT_CMD": fake})
        self.assertEqual(code, 0)
        self.assertIn("ActivityManager", out)
        with open(marker) as f:
            self.assertEqual(f.read(), "-v threadtime -b main -d")

    def test_follow_and_permission_failure(self):
        fake = self.fake_logcat("print(%r)\n" % LOG.split("\n")[1])
        self.assertIn("ActivityManager", self.run_tool("-f", env={"SA_LOGCAT_CMD": fake})[1])
        denied = self.fake_logcat("import sys\nsys.stderr.write('Permission Denial: READ_LOGS')\nsys.exit(1)\n")
        code, _, err = self.run_tool(env={"SA_LOGCAT_CMD": denied})
        self.assertEqual(code, 2)
        self.assertIn("READ_LOGS", err)

    def test_missing_logcat_and_bad_usage(self):
        code, _, err = self.run_tool()
        self.assertEqual(code, 2)
        self.assertIn("not found", err)
        self.assertEqual(self.run_tool(self.log, "-f")[0], 2)
        self.assertEqual(self.run_tool(os.path.join(self.d, "none.log"))[0], 2)
        self.assertEqual(self.run_tool(self.log, "-n", "-1")[0], 2)


if __name__ == "__main__":
    unittest.main()
