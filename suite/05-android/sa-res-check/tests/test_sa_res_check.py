import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-res-check")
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

    def test_unused(self):
        os.makedirs(self.d + "/res/values")
        os.makedirs(self.d + "/res/layout")
        self.write("res/values/s.xml", '<resources><string name="a.b">x</string><string name="used">y</string><string name="c.d">w</string><string name="dead">z</string></resources>')
        self.write("res/layout/main.xml", '<v t="@string/used"/>')
        self.write("res/layout/old.xml", "<v/>")
        self.write("M.java", "R.layout.main; R.string.a_b;\n// @string/c.d")
        code, out, _ = self.run_tool(self.d)
        self.assertEqual(code, 1)
        self.assertIn("string/dead", out)
        self.assertIn("layout/old", out)
        self.assertIn("2 possibly unused of 6", out)

    def test_no_resources(self):
        self.assertEqual(self.run_tool(self.d)[0], 2)

if __name__ == "__main__":
    unittest.main()
