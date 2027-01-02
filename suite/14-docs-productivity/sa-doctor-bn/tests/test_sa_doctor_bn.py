import os, subprocess, sys, tempfile, unittest
from pathlib import Path
TOOL = str(Path(__file__).resolve().parents[1] / "src" / "sa-doctor-bn")


def run(*args, **kw):
    return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, **kw)


class Doctor(unittest.TestCase):
    def test_pipe(self):
        r = run(input="ModuleNotFoundError: No module named 'flask'\n")
        self.assertEqual(r.returncode, 0)
        self.assertIn("pip install flask", r.stdout)
        self.assertIn("sa search nmap", run(input="bash: nmap: command not found\n").stdout)

    def test_ssh_key_is_not_file_permission(self):
        self.assertIn("SSH key", run(input="git@github.com: Permission denied (publickey).\n").stdout)

    def test_unknown_does_not_guess(self):
        self.assertEqual(run(input="something odd\n").returncode, 1)

    def test_run_keeps_exit_code(self):
        r = run("run", "--", sys.executable, "-c", "print(x)")
        self.assertEqual(r.returncode, 1)
        self.assertIn("NameError", r.stderr)
        self.assertIn("করণীয়", r.stderr)
        self.assertEqual(run("run", "--", "no-such-cmd-zz").returncode, 127)


if __name__ == "__main__":
    unittest.main()
