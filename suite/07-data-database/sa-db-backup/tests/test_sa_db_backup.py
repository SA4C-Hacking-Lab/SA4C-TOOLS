import json, os, sqlite3, urllib.request, urllib.error, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-db-backup")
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

    def make(self):
        p = os.path.join(self.d, "a #?.db")
        db = sqlite3.connect(p)
        db.execute("create table t(x)")
        db.execute("insert into t values (42)")
        db.commit()
        db.close()
        return p

    def test_backup_verify_no_overwrite(self):
        src, dst = self.make(), os.path.join(self.d, "b.db")
        self.assertEqual(self.run_tool("backup", src, dst)[0], 0)
        db = sqlite3.connect(dst)
        self.assertEqual(db.execute("select x from t").fetchone()[0], 42)
        db.close()
        self.assertEqual(self.run_tool("verify", dst)[0], 0)
        before = self.read(dst)
        self.assertEqual(self.run_tool("backup", src, dst)[0], 2)
        self.assertEqual(self.read(dst), before)

    def test_corrupt_source_leaves_nothing(self):
        bad, dst = self.write("bad", "not a database" * 100), os.path.join(self.d, "c.db")
        self.assertEqual(self.run_tool("backup", bad, dst)[0], 1)
        self.assertFalse(os.path.exists(dst))
        self.assertEqual(self.run_tool("verify", self.d + "/no")[0], 2)

if __name__ == "__main__":
    unittest.main()
