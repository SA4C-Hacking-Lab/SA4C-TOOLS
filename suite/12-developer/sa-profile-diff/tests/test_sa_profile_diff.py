import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-profile-diff")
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

    def test_formats(self):
        a = self.write("a", json.dumps({"packages": {"": {}, "node_modules/x": {"version": "1.0.0"}, "node_modules/y": {"version": "1.0.0"}}}))
        b = self.write("b", json.dumps({"packages": {"node_modules/x": {"version": "2.0.0"}, "node_modules/z": {"version": "1.0.0"}}}))
        code, out, _ = self.run_tool(a, b)
        self.assertEqual((code, out), (1, "~ x 1.0.0 -> 2.0.0\n- y 1.0.0\n+ z 1.0.0\n3 change(s)\n"))
        r = self.write("r", "# c\nflask==1.0\n")
        c = self.write("c", '[[package]]\nname = "flask"\nversion = "1.0"\n')
        self.assertEqual(self.run_tool(r, c)[0], 0)
        self.assertEqual(self.run_tool(r, self.write("e", "nothing"))[0], 2)

if __name__ == "__main__":
    unittest.main()
