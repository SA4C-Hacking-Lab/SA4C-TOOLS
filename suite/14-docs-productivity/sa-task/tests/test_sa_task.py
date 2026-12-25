import os, subprocess, sys, tempfile, time, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-task")


class SaTask(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = os.path.realpath(tmp.name)

    def tasks(self, text):
        with open(os.path.join(self.d, "sa-tasks.toml"), "w", encoding="utf-8") as f:
            f.write(text)

    def run_tool(self, *args, timeout=60):
        return subprocess.run([sys.executable, TOOL, *args], cwd=self.d, capture_output=True, text=True,
                              encoding="utf-8", timeout=timeout)

    def log(self):
        path = os.path.join(self.d, "log")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return f.read().split()

    def test_list_show_and_run(self):
        self.tasks('[tasks.build]\ndesc = "বানাও"\nrun = ["echo one >> log", "echo two >> log"]\n[tasks.empty]\ndeps = ["build"]\n')
        out = self.run_tool("list").stdout
        self.assertIn("build", out)
        self.assertIn("বানাও", out)
        self.assertIn("run: echo one >> log", self.run_tool("show", "build").stdout)
        self.assertEqual(self.run_tool("run", "build").returncode, 0)
        self.assertEqual(self.log(), ["one", "two"])

    def test_dependencies_run_once_in_order(self):
        self.tasks('[tasks.a]\nrun = "echo a >> log"\n[tasks.b]\ndeps = ["a"]\nrun = "echo b >> log"\n'
                   '[tasks.c]\ndeps = ["a"]\nrun = "echo c >> log"\n[tasks.all]\ndeps = ["b", "c"]\nrun = "echo all >> log"\n')
        self.assertEqual(self.run_tool("run", "all").returncode, 0)
        self.assertEqual(self.log(), ["a", "b", "c", "all"])

    def test_failure_stops_and_returns_code(self):
        self.tasks('[tasks.bad]\nrun = ["echo first >> log", "exit 7", "echo never >> log"]\n[tasks.after]\ndeps = ["bad"]\nrun = "echo after >> log"\n')
        r = self.run_tool("run", "after")
        self.assertEqual(r.returncode, 7)
        self.assertEqual(self.log(), ["first"])
        self.assertIn("task bad failed", r.stderr)

    def test_extra_arguments_cannot_inject(self):
        self.tasks('[tasks.say]\nrun = "printf \'%s|\' >> log"\n')
        evil = "x; touch pwned; echo $(touch pwned2) `touch pwned3`"
        self.assertEqual(self.run_tool("run", "say", "--", evil, "two words").returncode, 0)
        self.assertEqual(sorted(os.listdir(self.d)), ["log", "sa-tasks.toml"])
        with open(os.path.join(self.d, "log"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "x; touch pwned; echo $(touch pwned2) `touch pwned3`|two words|")

    def test_env_cwd_and_timeout(self):
        os.mkdir(os.path.join(self.d, "sub"))
        self.tasks('[tasks.e]\ncwd = "sub"\nenv = { GREETING = "hi there" }\nrun = "echo $GREETING $(basename $PWD) >> ../log"\n'
                   '[tasks.slow]\ntimeout = 0.5\nrun = "sleep 30"\n')
        self.assertEqual(self.run_tool("run", "e").returncode, 0)
        self.assertEqual(self.log(), ["hi", "there", "sub"])
        started = time.time()
        self.assertEqual(self.run_tool("run", "slow").returncode, 124)
        self.assertLess(time.time() - started, 15)

    def test_dry_run_runs_nothing(self):
        self.tasks('[tasks.a]\nrun = "echo a >> log"\n')
        r = self.run_tool("run", "a", "--dry-run")
        self.assertEqual((r.returncode, self.log()), (0, []))
        self.assertIn("echo a >> log", r.stderr)

    def test_bad_files_are_refused_before_anything_runs(self):
        cases = {
            "loop": '[tasks.a]\ndeps = ["b"]\nrun = "echo a >> log"\n[tasks.b]\ndeps = ["a"]\nrun = "echo b >> log"\n',
            "unknown dep": '[tasks.a]\ndeps = ["zzz"]\nrun = "echo a >> log"\n',
            "typo key": '[tasks.a]\nrunn = "echo a >> log"\n',
            "bad cwd": '[tasks.a]\ncwd = "../x"\nrun = "echo a >> log"\n',
            "abs cwd": '[tasks.a]\ncwd = "/tmp"\nrun = "echo a >> log"\n',
            "bad name": '[tasks."a b"]\nrun = "echo a >> log"\n',
            "bad toml": "[tasks.a\nrun = 1",
            "bad env": '[tasks.a]\nenv = { "1X" = "v" }\nrun = "echo a >> log"\n',
            "bad timeout": '[tasks.a]\ntimeout = -5\nrun = "echo a >> log"\n',
            "empty": '[tasks.a]\ndesc = "nothing"\n',
        }
        for name, text in cases.items():
            self.tasks(text)
            r = self.run_tool("run", "a")
            self.assertEqual(r.returncode, 2, name)
            self.assertNotIn("Traceback", r.stderr)
            self.assertEqual(self.log(), [], name)

    def test_names_with_a_trailing_newline_are_not_accepted(self):
        self.tasks('[tasks."a\\n"]\nrun = "echo ran >> log"\n')
        self.assertEqual(self.run_tool("run", "a\n").returncode, 2)  # the name really is "a" + newline
        self.assertEqual(self.log(), [])
        self.tasks('[tasks.a]\nrun = "echo ran >> log"\nenv = { "X\\n" = "v" }\n')
        self.assertEqual(self.run_tool("run", "a").returncode, 2)
        self.assertEqual(self.log(), [])

    def test_cwd_symlink_escape_refused(self):
        outside = tempfile.mkdtemp()
        self.addCleanup(lambda: os.rmdir(outside))
        os.symlink(outside, os.path.join(self.d, "link"))
        self.tasks('[tasks.a]\ncwd = "link"\nrun = "echo a >> log"\n')
        self.assertEqual(self.run_tool("run", "a").returncode, 2)

    def test_missing_file_and_unknown_task(self):
        self.assertEqual(self.run_tool("list").returncode, 2)
        self.tasks('[tasks.a]\nrun = "true"\n')
        r = self.run_tool("run", "nope")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no such task", r.stderr)


if __name__ == "__main__":
    unittest.main()
