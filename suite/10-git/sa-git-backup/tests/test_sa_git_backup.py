import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-git-backup")
PY = sys.executable


class Case(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name

    def write(self, name, data):
        p = os.path.join(self.d, name)
        with open(p, "wb") as f:
            f.write(data.encode() if isinstance(data, str) else data)
        return p

    def read(self, p):
        with open(p, "rb") as f:
            return f.read()

    def run_tool(self, *args, data=None, env=None):
        r = subprocess.run([PY, "-B", TOOL, *args], input=data.encode() if data else None, capture_output=True,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8", **(env or {})), timeout=60)
        return r.returncode, r.stdout.decode(), r.stderr.decode()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.d + "/r", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                              check=True, capture_output=True, text=True).stdout

    def repo(self):
        os.mkdir(self.d + "/r")
        self.git("init", "-q", "-b", "main")

    def commit(self, message):
        self.write("r/f", message)
        self.git("add", "f")
        self.git("commit", "-qm", message)

    def test_backup_restores(self):
        self.repo()
        self.commit("one")
        self.git("branch", "other")
        out = self.d + "/b.bundle"
        code, text, _ = self.run_tool("backup", self.d + "/r", out)
        self.assertEqual(code, 0)
        self.assertIn("OK", text)
        before = self.read(out)
        self.assertEqual(self.run_tool("backup", self.d + "/r", out)[0], 2)
        self.assertEqual(self.read(out), before)
        self.write("bad", before[:-40])
        self.assertEqual(self.run_tool("verify", self.d + "/bad")[0], 2)

    def test_failed_verification_removes_bundle(self):
        import importlib.machinery, types
        m = types.ModuleType("m")
        importlib.machinery.SourceFileLoader("m", TOOL).exec_module(m)
        self.repo()
        self.commit("one")

        def broken(path):
            raise RuntimeError("damaged")

        m.verify = broken
        with self.assertRaises(RuntimeError):
            m.backup(self.d + "/r", self.d + "/x")
        self.assertFalse(os.path.exists(self.d + "/x"))

    def test_empty_repo_leaves_nothing(self):
        self.repo()
        self.assertEqual(self.run_tool("backup", self.d + "/r", self.d + "/e")[0], 2)
        self.assertFalse(os.path.exists(self.d + "/e"))

if __name__ == "__main__":
    unittest.main()
