import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-ci-check")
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

    def test_problems(self):
        p = self.write("w.yml", "on: pull_request_target\njobs:\n  a:\n    runs-on: x\n    steps:\n      - uses: a/b@main\n      - uses: a/c@v4\n        with:\n          ref: ${{ github.event.pull_request.head.sha }}\n      - run: |\n          echo ${{ github.event.issue.title }}\n          echo ${{ secrets.K }}\n")
        code, out, _ = self.run_tool(p)
        self.assertEqual(code, 1)
        for text in (":6: warn: action not pinned", ":9: error: pull_request_target", ":11: error: untrusted", ":12: warn: a secret", "permissions"):
            self.assertIn(text, out)
        self.assertNotIn("a/c", out)

    def test_clean(self):
        p = self.write("w.yml", 'on: push\npermissions:\n  contents: read\njobs:\n  a:\n    runs-on: x\n    steps:\n      - env:\n          T: ${{ github.event.head_commit.message }}\n        run: echo "$T"\n')
        self.assertEqual(self.run_tool(p)[:2], (0, ""))

if __name__ == "__main__":
    unittest.main()
