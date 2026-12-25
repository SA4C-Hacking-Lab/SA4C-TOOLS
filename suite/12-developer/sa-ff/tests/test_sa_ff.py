import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-ff")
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

    def module(self):
        import importlib.machinery, types
        m = types.ModuleType("m")
        importlib.machinery.SourceFileLoader("m", TOOL).exec_module(m)
        return m

    def test_filter_and_pick(self):
        self.assertEqual(self.run_tool("-f", "abc", data="a-b-c\nxxabc\nzzz\n")[1], "xxabc\na-b-c\n")
        self.assertEqual(self.run_tool("-f", "q", data="a\n")[0], 1)
        m = self.module()
        out = io.StringIO()
        self.assertEqual(m.interact(["apple", "banana"], io.StringIO("ban\n1\n"), out), "banana")
        self.assertIsNone(m.interact(["a"], io.StringIO("\n"), out))

if __name__ == "__main__":
    unittest.main()
