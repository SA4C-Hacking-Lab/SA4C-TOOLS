import gzip, json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-logscan")


class SaLogscan(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def run_tool(self, text, *args, name="a.log"):
        path = os.path.join(self.d, name)
        with (gzip.open if name.endswith(".gz") else open)(path, "wb") as f:
            f.write(text.encode("utf-8"))
        r = subprocess.run([sys.executable, TOOL, "--json", *args, path], capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)

    def test_groups_repeats(self):
        log = ("2026-12-17 10:00:01 ERROR user 15 from 10.0.0.1 failed\n"
               "2026-12-17 10:00:09 ERROR user 99 from 10.0.0.7 failed\n"
               "2026-12-17 10:00:10 WARNING disk 91% full\nINFO 0 errors found\n")
        code, out = self.run_tool(log)
        self.assertEqual(code, 1)
        self.assertEqual([(g["level"], g["count"], g["line"]) for g in out["groups"]], [("error", 2, 1), ("warn", 1, 3)])

    def test_logcat_python_and_filters(self):
        log = ("12-17 10:00:00.000  12  13 E App: boom\n12-17 10:00:00.000  12  13 I App: ERROR word only\n"
               "F/libc: signal 11\nValueError: bad বাংলা\nlevel=warn msg=slow\n")
        totals = self.run_tool(log)[1]["totals"]
        self.assertEqual(totals, {"warn": 1, "error": 2, "fatal": 1})
        self.assertEqual(self.run_tool(log, "-l", "fatal")[1]["totals"]["error"], 0)
        self.assertEqual(len(self.run_tool(log, "-g", "VALUE")[1]["groups"]), 1)

    def test_gzip_and_long_line(self):
        out = self.run_tool("ERROR " + "x" * 100000 + " WARN\nERROR y\n", name="a.log.gz")[1]
        self.assertEqual((out["lines"], out["totals"]["error"]), (2, 2))

    def test_clean_and_missing(self):
        self.assertEqual(self.run_tool("all good\n")[0], 0)
        r = subprocess.run([sys.executable, TOOL, os.path.join(self.d, "no")], capture_output=True)
        self.assertEqual(r.returncode, 2)

    def test_damaged_gzip(self):
        path = os.path.join(self.d, "bad.gz")
        with open(path, "wb") as f:
            f.write(b"nope")
        r = subprocess.run([sys.executable, TOOL, path], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
