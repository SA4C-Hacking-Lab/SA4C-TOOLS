import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-logtail")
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

    def test_last_lines_grep_and_names(self):
        a, b = self.write("a.log", "1\n2\nERR 3\n"), self.write("b.log", "ERR \x1b[31m\nlast")
        self.assertEqual(self.run_tool("--no-follow", "-n", "1", a)[1], "ERR 3\n")
        self.assertEqual(self.run_tool("--no-follow", "-g", "ERR", a, b)[1], "a.log| ERR 3\nb.log| ERR ?[31m\n")
        self.assertEqual(self.run_tool("--no-follow", self.d)[0], 2)

    def test_follow_append_truncate_rotate(self):
        a = self.write("a.log", "")
        p = subprocess.Popen([PY, "-B", TOOL, a], stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.wait)
        self.addCleanup(p.stdout.close)
        self.addCleanup(p.kill)
        time.sleep(0.5)
        with open(a, "a") as f:
            f.write("first line here\n")
        self.assertEqual(p.stdout.readline(), "first line here\n")
        self.write("a.log", "cut\n")
        self.assertEqual(p.stdout.readline(), "cut\n")
        os.rename(a, a + ".1")
        self.write("a.log", "rotated\n")
        self.assertEqual(p.stdout.readline(), "rotated\n")

if __name__ == "__main__":
    unittest.main()
