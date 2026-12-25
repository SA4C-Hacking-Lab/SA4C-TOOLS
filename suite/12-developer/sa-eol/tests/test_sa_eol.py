import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-eol")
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

    def test_report_and_preview_do_not_write(self):
        p = self.write("a", "a \r\nb\n")
        self.assertIn("LF 1, CRLF 1, CR 0, trailing 1", self.run_tool(p)[1])
        self.assertEqual(self.run_tool("--to", "lf", p)[0], 1)
        self.assertEqual(self.read(p), b"a \r\nb\n")

    def test_apply(self):
        p = self.write("a", "a \r\nb\t\rc  ")
        self.run_tool("--to", "lf", "--trim", "--final-newline", "--apply", p)
        self.assertEqual(self.read(p), b"a\nb\nc\n")
        self.run_tool("--to", "crlf", "--apply", p)
        self.assertEqual(self.read(p), b"a\r\nb\r\nc\r\n")

    def test_binary_and_usage(self):
        p = self.write("a", b"\0 \r\n")
        self.run_tool("--to", "lf", "--apply", p)
        self.assertEqual(self.read(p), b"\0 \r\n")
        self.assertEqual(self.run_tool("--apply", p)[0], 2)
        self.assertEqual(self.run_tool(p + "x")[0], 2)


if __name__ == "__main__":
    unittest.main()
