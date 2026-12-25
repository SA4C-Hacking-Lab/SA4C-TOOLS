import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-mon")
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

    def test_system_csv_and_no_overwrite(self):
        p = os.path.join(self.d, "u.csv")
        self.assertEqual(self.run_tool("-c", "2", "-n", "0.1", "-o", p)[0], 0)
        lines = self.read(p).decode().splitlines()
        self.assertEqual((lines[0], len(lines)), ("time,cpu_percent,used_mb", 3))
        self.assertGreater(int(lines[1].split(",")[2]), 0)
        self.assertEqual(self.run_tool("-c", "1", "-o", p)[0], 2)

    def test_process(self):
        out = self.run_tool("-p", str(os.getpid()), "-c", "1", "-n", "0.1")[1].splitlines()
        self.assertEqual(out[0], "time,cpu_percent,rss_mb")
        self.assertGreater(int(out[1].split(",")[2]), 0)
        self.assertEqual(self.run_tool("-p", "999999999", "-c", "1")[0], 2)


if __name__ == "__main__":
    unittest.main()
