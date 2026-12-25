import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-snippet")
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

    def tool(self, *args, data=None):
        return self.run_tool(*args, data=data, env={"SA_SNIPPETS": self.d + "/s.json"})

    def test_cycle(self):
        self.assertEqual(self.tool("add", "a", "echo বাংলা")[0], 0)
        self.assertEqual(self.tool("add", "a", "x")[0], 2)
        self.assertEqual(self.tool("show", "a")[1], "echo বাংলা\n")
        self.tool("add", "b", data="two\nlines\n")
        self.assertEqual(self.tool("list", "LINES")[1], "b: two\n")
        self.assertEqual(os.stat(self.d + "/s.json").st_mode & 0o777, 0o600)
        self.assertEqual(self.tool("remove", "a")[0], 0)
        self.assertEqual(self.tool("show", "a")[0], 2)

    def test_damaged_store_is_kept(self):
        p = self.write("s.json", "{broken")
        self.assertEqual(self.tool("add", "a", "x")[0], 2)
        self.assertEqual(self.read(p), b"{broken")

if __name__ == "__main__":
    unittest.main()
