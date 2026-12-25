import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-bn-text")
PY = sys.executable


def start(case, *args, stream="stdout"):
    p = subprocess.Popen([PY, "-B", TOOL, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    case.addCleanup(p.wait)
    case.addCleanup(p.stdout.close)
    case.addCleanup(p.stderr.close)
    case.addCleanup(p.kill)
    return p, getattr(p, stream).readline().split()[0]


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

    def test_clean_keeps_joiners(self):
        raw = "\ufeffক\u09c7\u09be\u200b র\u200d্য\u00a0x"
        self.assertEqual(self.run_tool(data=raw)[1], "ক\u09cb র\u200d্য x")
        code, out, _ = self.run_tool("--check", data=raw)
        self.assertEqual(code, 1)
        self.assertIn("invisible: 2", out)
        self.assertEqual(self.run_tool("--check", data="ভালো")[0], 0)
        p = self.write("a", "keep")
        self.assertEqual(self.run_tool("-o", p, data="x")[0], 2)
        self.assertEqual(self.read(p), b"keep")

if __name__ == "__main__":
    unittest.main()
