import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-todo")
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

    def test_comments_only(self):
        self.write("a.py", "TODO_LIST = 1\nx = 2  # TODO: fix this\n/* FIXME later */\n")
        self.write("b.bin", b"\0# TODO x")
        code, out, _ = self.run_tool(self.d, "--json", "--fail")
        items = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual([(i["line"], i["tag"], i["text"]) for i in items], [(2, "TODO", "fix this"), (3, "FIXME", "later")])

    def test_custom_tag_and_errors(self):
        self.write("a", "// NOTE hi\n# TODO no\n")
        self.assertIn("1 item(s)", self.run_tool(self.d, "-t", "NOTE")[1])
        self.assertEqual(self.run_tool(self.d + "/no")[0], 2)

if __name__ == "__main__":
    unittest.main()
