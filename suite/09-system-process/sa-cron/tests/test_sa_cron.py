import json, os, gzip, zipfile, struct, hashlib, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-cron")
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

    def module(self):
        import importlib.machinery, types
        m = types.ModuleType("c")
        importlib.machinery.SourceFileLoader("c", TOOL).exec_module(m)
        return m

    def test_next_times(self):
        import datetime
        m = self.module()
        now = datetime.datetime(2026, 12, 23, 10, 7)  # a Wednesday
        nxt = lambda e: m.next_time(m.parse(e), now).strftime("%m-%d %H:%M")
        self.assertEqual(nxt("*/15 * * * *"), "12-23 10:15")
        self.assertEqual(nxt("0 9 * * 0"), "12-27 09:00")
        self.assertEqual(nxt("0 0 1 * 5"), "12-25 00:00")
        for bad in ("* * * *", "60 * * * *", "*/0 * * * *", "0 0 31 2 *"):
            with self.assertRaises(ValueError):
                m.next_time(m.parse(bad), now)

    def test_add_list_remove(self):
        env = {"SA_CRONTAB": self.d + "/tab"}
        self.assertEqual(self.run_tool("add", "0 1 * * *", "echo a  b", env=env)[0], 0)
        self.assertIn("echo a  b", self.run_tool("list", env=env)[1])
        self.assertEqual(self.run_tool("add", "bad", "x", env=env)[0], 2)
        self.assertEqual(self.run_tool("remove", "2", env=env)[0], 2)
        self.assertEqual(self.run_tool("remove", "1", env=env)[0], 0)
        self.assertEqual(self.run_tool("list", env=env)[1], "")

if __name__ == "__main__":
    unittest.main()
