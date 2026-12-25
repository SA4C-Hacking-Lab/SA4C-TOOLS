import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-watch")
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

    def test_shows_change(self):
        p = self.write("n", "")
        code = "import sys;p=sys.argv[1];open(p,'a').write('x');print(open(p).read())"
        rc, out, _ = self.run_tool("-n", "0.1", "--exit-on-change", "-c", "5", "--", PY, "-c", code, p)
        self.assertEqual(rc, 0)
        self.assertIn("run 2", out)
        self.assertIn("+xx", out)

    def test_no_change_timeout_and_errors(self):
        rc, out, _ = self.run_tool("-n", "0.1", "-c", "3", "--", PY, "-c", "print(1)")
        self.assertEqual((rc, out.count("== run")), (0, 1))
        self.assertIn("timeout", self.run_tool("-c", "1", "-t", "0.2", "--", "sleep", "5")[1])
        self.assertEqual(self.run_tool("--", "no-such-cmd-xyz")[0], 127)
        self.assertEqual(self.run_tool("-n", "0", "--", "true")[0], 2)


if __name__ == "__main__":
    unittest.main()
