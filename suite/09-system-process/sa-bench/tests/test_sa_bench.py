import json, os, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-bench")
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

    def test_json_and_failures(self):
        rc, out, _ = self.run_tool("-n", "3", "--json", PY + " -c pass")
        r = json.loads(out)[0]
        self.assertEqual((rc, r["runs"], r["failures"]), (0, 3, 0))
        self.assertTrue(r["min"] <= r["median"] <= r["max"])
        self.assertEqual(self.run_tool("-n", "2", "false")[0], 1)

    def test_errors_and_no_shell(self):
        self.assertEqual(self.run_tool("no-such-cmd-xyz")[0], 2)
        self.assertEqual(self.run_tool("-n", "0", "true")[0], 2)
        p = os.path.join(self.d, "f")
        self.run_tool("-n", "1", "-w", "0", "true ; touch " + p)
        self.assertFalse(os.path.exists(p))


if __name__ == "__main__":
    unittest.main()
