import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-git-clean")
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
        return subprocess.run(["git", "-C", self.d, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                              check=True, capture_output=True, text=True).stdout

    def commit(self, name, data="x"):
        self.write(name, data)
        self.git("add", name)
        self.git("commit", "-qm", name)

    def test_preview_then_delete_only_merged(self):
        self.git("init", "-q", "-b", "main")
        self.commit("a")
        self.git("branch", "old")
        self.git("branch", "kept")
        self.git("checkout", "-qb", "wip")
        self.commit("b")
        self.git("checkout", "-q", "main")
        self.assertIn("old", self.run_tool(self.d, "--keep", "kept")[1])
        self.assertIn("old", self.git("branch"))
        self.assertEqual(self.run_tool(self.d, "--keep", "kept", "--apply")[0], 0)
        names = self.git("branch", "--format=%(refname:short)").split()
        self.assertEqual(sorted(names), ["kept", "main", "wip"])

    def test_errors(self):
        self.assertEqual(self.run_tool(self.d)[0], 2)
        self.git("init", "-q")
        self.commit("a")
        self.assertEqual(self.run_tool(self.d, "--base", "--all")[0], 2)

if __name__ == "__main__":
    unittest.main()
