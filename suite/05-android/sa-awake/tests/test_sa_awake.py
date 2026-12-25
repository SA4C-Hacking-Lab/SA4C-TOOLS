import json, os, base64, urllib.request, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-awake")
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

    def helpers(self):
        for name in ("termux-wake-lock", "termux-wake-unlock"):
            os.chmod(self.write(name, "#!/bin/sh\necho %s >> %s/log\n" % (name, self.d)), 0o755)
        return {"PATH": self.d + ":/usr/bin:/bin"}

    def test_lock_released_after_failure(self):
        env = self.helpers()
        self.assertEqual(self.run_tool("--", "sh", "-c", "exit 4", env=env)[0], 4)
        self.assertEqual(self.read(self.d + "/log").split(), [b"termux-wake-lock", b"termux-wake-unlock"])

    def test_without_helpers_is_honest(self):
        code, _, err = self.run_tool("--", "/bin/true", env={"PATH": self.d})
        self.assertEqual(code, 0)
        self.assertIn("WITHOUT a wake lock", err)

if __name__ == "__main__":
    unittest.main()
