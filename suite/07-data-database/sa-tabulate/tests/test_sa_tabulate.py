import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-tabulate")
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

    def test_align_csv_quotes(self):
        self.assertEqual(self.run_tool("-d", ",", "-H", data='a,bb\n"x,y",2\n')[1], "a    bb\n---  --\nx,y  2\n")

    def test_markdown_pipe_and_ragged(self):
        self.assertEqual(self.run_tool("-d", ",", "-m", data="a,b\nx|y\n")[1], "| a    | b   |\n| ---- | --- |\n| x\\|y |     |\n")

    def test_wide_chars_control_and_errors(self):
        self.assertEqual(self.run_tool(data="界 a\nxx b\n")[1], "界  a\nxx  b\n")
        self.assertNotIn("\x1b", self.run_tool(data="a\x1b[31m b\n")[1])
        self.assertEqual(self.run_tool(os.path.join(self.d, "no"))[0], 2)
        self.assertEqual(self.run_tool("-d", "ab", data="x")[0], 2)


if __name__ == "__main__":
    unittest.main()
