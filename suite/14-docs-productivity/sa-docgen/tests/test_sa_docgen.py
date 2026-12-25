import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-docgen")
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

    def test_shell(self):
        p = self.write("a.sh", "#!/bin/sh\n# Tool intro\n\n# Say hello\nhello() {\n  :\n}\nfunction bare {\n :\n}\n_private() { :; }\n")
        code, out, _ = self.run_tool(p)
        self.assertEqual(code, 0)
        for text in ("## a.sh\n\nTool intro", "### `hello()`\n\nSay hello", "### `bare()`\n\n_No description._"):
            self.assertIn(text, out)
        self.assertNotIn("_private", out)
        self.assertEqual(self.run_tool("--strict", p)[0], 1)

    def test_python_is_not_executed(self):
        mark = os.path.join(self.d, "ran")
        p = self.write("a.py", 'open(%r, "w")\n\n# Adds\ndef add(a, b=1):\n    pass\n\nclass C:\n    """A class."""\n    def m(self):\n        """Method."""\n' % mark)
        out = self.run_tool(p)[1]
        for text in ("### `add(a, b=1)`\n\nAdds", "### `class C`\n\nA class.", "### `C.m(self)`\n\nMethod."):
            self.assertIn(text, out)
        self.assertFalse(os.path.exists(mark))

    def test_errors_and_no_overwrite(self):
        good = self.write("a.sh", "f() { :; }\n")
        out = self.write("o", "keep")
        self.assertEqual(self.run_tool(good, "-o", out)[0], 2)
        self.assertEqual(self.read(out), b"keep")
        for name, data in (("b.py", "def ("), ("c.txt", "x")):
            code, stdout, _ = self.run_tool(good, self.write(name, data))
            self.assertEqual((code, stdout), (2, ""))

if __name__ == "__main__":
    unittest.main()
