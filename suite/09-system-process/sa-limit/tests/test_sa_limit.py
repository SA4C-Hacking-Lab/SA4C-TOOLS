import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-limit")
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

    def test_exit_code_and_timeout_kills_children(self):
        self.assertEqual(self.run_tool("-t", "5", "--", "sh", "-c", "exit 7")[0], 7)
        p = os.path.join(self.d, "late")
        self.assertEqual(self.run_tool("-t", "0.3", "--", "sh", "-c", "(sleep 1; touch %s) >/dev/null 2>&1 & wait" % p)[0], 124)
        time.sleep(1.3)
        self.assertFalse(os.path.exists(p))

    def test_file_size_and_usage(self):
        p = os.path.join(self.d, "big")
        rc = self.run_tool("--file-size", "1", "--", PY, "-c", "open(%r,'wb').write(bytes(3<<20))" % p)[0]
        self.assertNotEqual(rc, 0)
        self.assertLessEqual(os.path.getsize(p), 1 << 20)
        self.assertEqual(self.run_tool("--", "true")[0], 2)
        self.assertEqual(self.run_tool("-t", "1", "--", "no-such-cmd-xyz")[0], 127)


if __name__ == "__main__":
    unittest.main()
