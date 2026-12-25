import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-gradle-doctor")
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

    def test_finds_problems(self):
        os.makedirs(os.path.join(self.d, "gradle/wrapper"))
        self.write("gradle/wrapper/gradle-wrapper.properties", "distributionUrl=http\\://x/g.zip\n")
        self.write("build.gradle", "// jcenter()\nrepositories { jcenter() }\nimplementation 'a.b:c:1.+'\nstorePassword 'abc'\n")
        code, out, _ = self.run_tool(self.d)
        self.assertEqual(code, 1)
        for text in ("gradlew is missing", "wrapper.jar", "http, not", "jcenter", "a.b:c:1.+", "signing password"):
            self.assertIn(text, out)
        self.assertNotIn("abc", out)

    def test_clean_and_not_gradle(self):
        self.assertEqual(self.run_tool(self.d)[0], 2)
        os.makedirs(os.path.join(self.d, "gradle/wrapper"))
        self.write("gradle/wrapper/gradle-wrapper.jar", "x")
        self.write("gradle/wrapper/gradle-wrapper.properties", "distributionUrl=https\\://x/g.zip\n")
        os.chmod(self.write("gradlew", "#!/bin/sh\n"), 0o755)
        self.write("settings.gradle", "// jcenter()\n")
        self.assertEqual(self.run_tool(self.d)[0], 0)

if __name__ == "__main__":
    unittest.main()
