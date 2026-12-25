import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-jobs")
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

    def job(self, *args):
        return self.run_tool(*args, env={"SA_JOBS_DIR": self.d})

    def wait_for(self, text):
        for _ in range(100):
            out = self.job("list")[1]
            if text in out:
                return
            time.sleep(0.1)
        self.fail(out)

    def test_finish_log_remove(self):
        self.assertEqual(self.job("start", "a", "--", PY, "-c", "print('hello');raise SystemExit(3)")[0], 0)
        self.wait_for("exit 3")
        self.assertIn("hello", self.job("log", "a")[1])
        self.assertEqual(self.job("start", "a", "--", "true")[0], 1)
        self.assertEqual(self.job("remove", "a")[0], 0)

    def test_stop_and_guards(self):
        self.job("start", "s", "--", "sleep", "30")
        self.wait_for("running")
        self.assertEqual(self.job("remove", "s")[0], 1)
        self.assertEqual(self.job("stop", "s")[0], 0)
        self.wait_for("exit -15")
        self.assertEqual(self.job("log", "../x")[0], 2)
        self.assertEqual(self.job("stop", "nope")[0], 1)


if __name__ == "__main__":
    unittest.main()
