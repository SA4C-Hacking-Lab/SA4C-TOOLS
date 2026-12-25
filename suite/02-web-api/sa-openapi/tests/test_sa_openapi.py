import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-openapi")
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

    def test_problems(self):
        doc = {"openapi": "3.0.0", "info": {"title": "t"}, "components": {"parameters": {"I": {"name": "id", "in": "path"}}},
               "paths": {"/a/{id}": {"get": {"operationId": "x", "responses": {"200": {}}, "parameters": [{"$ref": "#/components/parameters/I"}]}},
                         "/b/{n}": {"post": {"operationId": "x"}}}}
        code, out, _ = self.run_tool(self.write("a.json", json.dumps(doc)))
        self.assertEqual(code, 1)
        for text in ("info.version", "no responses", "duplicate operationId", "{n} is not declared", "2 endpoint(s), 4 problem(s)"):
            self.assertIn(text, out)

    def test_not_openapi(self):
        self.assertEqual(self.run_tool(self.write("a.json", "{}"))[0], 2)
        self.assertEqual(self.run_tool(self.write("b.json", "{"))[0], 2)

if __name__ == "__main__":
    unittest.main()
