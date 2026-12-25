import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-phantom")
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

    def test_findings(self):
        import importlib.machinery, types
        m = types.ModuleType("p")
        importlib.machinery.SourceFileLoader("p", TOOL).exec_module(m)
        self.assertIn("has the phantom", m.findings(33, 3)[0])
        self.assertIn("no phantom", m.findings(30, 3)[0])
        self.assertIn("unknown", m.findings(None, 3)[0])
        self.assertIn("(high)", m.findings(33, 30)[1])
        self.assertGreaterEqual(m.own_processes(), 1)
        self.assertEqual(self.run_tool()[0], 0)

if __name__ == "__main__":
    unittest.main()
