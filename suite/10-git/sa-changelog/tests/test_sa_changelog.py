import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-changelog")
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

    def test_since_tag(self):
        self.repo()
        self.commit("feat: old")
        self.git("tag", "v1")
        self.commit("fix(ui): bug")
        self.commit("feat!: api")
        self.commit("plain")
        out = self.run_tool(self.d + "/r")[1]
        self.assertNotIn("old", out)
        for text in ("### Breaking changes\n- api", "### Fixes\n- bug", "### Other\n- plain"):
            self.assertIn(text, out)
        self.assertEqual(self.run_tool(self.d + "/r", "--since=--all")[0], 2)

if __name__ == "__main__":
    unittest.main()
