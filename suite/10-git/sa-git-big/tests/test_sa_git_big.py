import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-git-big")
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

    def test_finds_deleted_big_file(self):
        self.git("init", "-q")
        self.commit("small", "a")
        self.commit("বড় file", "b" * 5000)
        self.git("rm", "-q", "বড় file")
        self.git("commit", "-qm", "rm")
        out = self.run_tool(self.d, "-n", "1")[1]
        self.assertIn("বড় file", out)
        self.assertIn("4.9 KB", out)
        self.assertEqual(len(out.splitlines()), 1)

    def test_not_a_repo(self):
        self.assertEqual(self.run_tool(self.d)[0], 2)

if __name__ == "__main__":
    unittest.main()
