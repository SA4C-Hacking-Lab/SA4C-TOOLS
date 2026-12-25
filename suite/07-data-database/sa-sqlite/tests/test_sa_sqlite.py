import json, os, sqlite3, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-sqlite")


class SaSqlite(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.path = os.path.join(self.d, "my #1?.db")
        db = sqlite3.connect(self.path)
        db.execute('CREATE TABLE "user list" (id INTEGER, name TEXT, raw BLOB)')
        db.executemany('INSERT INTO "user list" VALUES (?,?,?)', [(1, "রিনা", b"\x01"), (2, None, None), (3, "c", None)])
        db.commit()
        db.close()
        with open(self.path, "rb") as f:
            self.before = f.read()

    def run_tool(self, *args, path=None):
        return subprocess.run([sys.executable, TOOL, path or self.path, *args], cwd=self.d, capture_output=True,
                              encoding="utf-8", timeout=30, env=dict(os.environ, PYTHONIOENCODING="utf-8"))

    def test_tables_schema_show(self):
        self.assertIn("user list", self.run_tool("tables").stdout)
        self.assertIn("CREATE TABLE", self.run_tool("schema", "user list").stdout)
        out = self.run_tool("show", "user list", "-n", "1")
        self.assertIn("রিনা", out.stdout)
        self.assertIn("first 1 rows", out.stderr)

    def test_query_json_and_export(self):
        rows = json.loads(self.run_tool("query", 'SELECT * FROM "user list" ORDER BY id', "-f", "json").stdout)
        self.assertEqual(rows[0], {"id": 1, "name": "রিনা", "raw": "x'01'"})
        args = ("show", "user list", "-f", "csv", "-o", "out.csv")
        self.assertEqual(self.run_tool(*args).returncode, 0)
        with open(os.path.join(self.d, "out.csv"), encoding="utf-8") as f:
            self.assertEqual(len(f.read().splitlines()), 4)
        self.assertEqual(self.run_tool(*args).returncode, 2)

    def test_cannot_change_or_create(self):
        for sql in ('DELETE FROM "user list"', 'DROP TABLE "user list"', "ATTACH 'new.db' AS x",
                    "VACUUM INTO 'copy.db'", "PRAGMA journal_mode=WAL", "CREATE TEMP TABLE t(a)",
                    "SELECT 1; DELETE FROM \"user list\""):
            self.assertEqual(self.run_tool("query", sql).returncode, 2, sql)
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), self.before)
        self.assertEqual(os.listdir(self.d), [os.path.basename(self.path)])

    def test_timeout(self):
        sql = "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT count(*) FROM c"
        self.assertEqual(self.run_tool("query", sql, "--timeout", "0.5").returncode, 2)

    def test_bad_input(self):
        missing = os.path.join(self.d, "no.db")
        self.assertEqual(self.run_tool("tables", path=missing).returncode, 2)
        self.assertFalse(os.path.exists(missing))
        junk = os.path.join(self.d, "junk")
        with open(junk, "w") as f:
            f.write("not a database" * 100)
        self.assertEqual(self.run_tool("tables", path=junk).returncode, 2)
        self.assertEqual(self.run_tool("show", "nope").returncode, 2)


if __name__ == "__main__":
    unittest.main()
