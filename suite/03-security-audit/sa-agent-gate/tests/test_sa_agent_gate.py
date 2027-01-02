import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-agent-gate")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.t = Path(t.name).resolve()


class Gate(Base):
    def setUp(self):
        super().setUp()
        self.env = {**os.environ, "SA_GATE_HOME": str(self.t / "g")}

    def g(self, *a, **kw):
        return run(*a, env=self.env, start_new_session=True, **kw)  # no terminal to ask

    def code(self, text):
        import shlex
        return self.g("check", "--", *shlex.split(text)).returncode

    def test_decisions(self):
        self.assertEqual(self.code("ls -l"), 0)
        for text in ["rm x", "cat .env", "cat /proc/self/environ", "grep -r key .", "grep -d recurse key .", "date -us 1", "python x.py"]:
            self.assertEqual(self.code(text), 1, text)
        self.assertEqual(self.code("rm -rf /"), 2)

    def test_shell_tricks_never_auto_run(self):
        for text in ["ls; touch pwned", "ls $(touch pwned)", "ls\ntouch pwned", "echo x > pwned", "cat ~/.s*"]:
            r = self.g("-c", text, cwd=self.t)
            self.assertEqual(r.returncode, 126, text)
        self.assertFalse((self.t / "pwned").exists())

    def test_secret_symlink(self):
        (self.t / "id_rsa").write_text("k")
        os.symlink("id_rsa", self.t / "plain")
        self.assertEqual(self.g("-c", "cat plain", cwd=self.t).returncode, 126)

    def test_stop_log_and_tamper(self):
        self.assertEqual(self.g("run", "--", "echo", "hi").stdout, "hi\n")
        self.g("stop")
        self.assertEqual(self.g("run", "--", "echo", "hi").returncode, 126)
        self.assertEqual(self.g("resume").returncode, 126)
        self.assertEqual(self.g("log", "--verify").returncode, 0)
        path = self.t / "g/log.jsonl"
        path.write_text(path.read_text().replace("hi", "yo", 1))
        self.assertEqual(self.g("log", "--verify").returncode, 2)

    def test_broken_policy_fails_closed(self):
        (self.t / "g").mkdir()
        (self.t / "g/policy.json").write_text("{bad")
        self.assertEqual(self.g("run", "--", "echo", "hi").returncode, 2)


if __name__ == "__main__":
    unittest.main()
