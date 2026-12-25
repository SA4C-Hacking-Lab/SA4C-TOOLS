import io, json, os, sqlite3, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-csv2db")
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

    def test_load(self):
        p = self.write("a.csv", 'id,na"me\n007,"x,y"\n\n2,বাংলা\n')
        db = self.d + "/a.db"
        self.assertEqual(self.run_tool(p, db, "-t", "drop table")[0], 0)
        c = sqlite3.connect(db)
        self.assertEqual(c.execute('select * from "drop table"').fetchall(), [("007", "x,y"), ("2", "বাংলা")])
        c.close()
        self.assertEqual(self.run_tool(p, db)[0], 2)

    def test_bad_rows_leave_no_database(self):
        for i, text in enumerate(("a,b\n1\n", "a,A\n1,2\n", "", 'a\n"open\n')):
            db = self.d + "/%d.db" % i
            self.assertEqual(self.run_tool(self.write("x.csv", text), db)[0], 1, text)
            self.assertFalse(os.path.exists(db))

if __name__ == "__main__":
    unittest.main()
