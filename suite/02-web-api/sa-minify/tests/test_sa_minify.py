import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-minify")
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

    def test_css(self):
        p = self.write("a.css", '/* c */\na :hover , b {\n  content: "  /* x */  " ;\n  width: calc(1px + 2px);\n}\n')
        self.assertEqual(self.run_tool(p)[1], 'a :hover,b{content:"  /* x */  ";width:calc(1px + 2px)}\n')

    def test_html(self):
        p = self.write("a.html", '<p   title="a  >  b">x    <!-- gone -->  y</p>\n<pre>  1\n  2</pre>\n<script>a  =  "<!-- s -->"</script>')
        out = self.run_tool(p)[1]
        self.assertIn('title="a  >  b"', out)
        self.assertIn("<pre>  1\n  2</pre>", out)
        self.assertIn('a  =  "<!-- s -->"', out)
        self.assertNotIn("gone", out)
        self.assertEqual(self.run_tool(p, "-o", p)[0], 2)
        self.assertEqual(self.run_tool(self.write("a.js", "x"))[0], 2)

if __name__ == "__main__":
    unittest.main()
