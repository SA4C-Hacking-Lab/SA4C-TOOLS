import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-help")
CATALOG = {"tools": [
    {"id": "T001", "name": "sa-unpack", "version": "1.0.0", "category": "Archive", "purpose": "zip/tar নিরাপদে খোলা",
     "examples": ["sa-unpack extract a.zip"]},
    {"id": "T006", "name": "sa-csv", "version": "1.0.0", "category": "Text", "purpose": "CSV বাছাই ও sort",
     "examples": ["sa-csv data.csv --stats price"]},
    {"id": "T009", "name": "sa-ports", "version": "1.0.0", "category": "Network", "purpose": "কোন port শোনা হচ্ছে", "examples": []},
]}


class SaHelp(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        self.catalog = os.path.join(self.d, "catalog.json")
        with open(self.catalog, "w", encoding="utf-8") as f:
            json.dump(CATALOG, f, ensure_ascii=False)
        bindir = os.path.join(self.d, "bin")
        os.mkdir(bindir)
        with open(os.path.join(bindir, "sa-csv"), "w") as f:
            f.write("#!/bin/sh\n")
        os.chmod(os.path.join(bindir, "sa-csv"), 0o755)
        self.bindir = bindir

    def run_tool(self, *args, catalog=None):
        env = dict(os.environ, SA_HELP_CATALOG=catalog or self.catalog, PATH=self.bindir + os.pathsep + "/nonexistent",
                   PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True, encoding="utf-8", env=env)
        return r.returncode, r.stdout, r.stderr

    def test_list_groups_and_marks_installed(self):
        code, out, _ = self.run_tool()
        self.assertEqual(code, 0)
        self.assertLess(out.index("Archive"), out.index("Network"))
        line = {l.split()[0]: l for l in out.splitlines() if l.strip().startswith("sa-")}
        self.assertIn("(not installed)", line["sa-unpack"])
        self.assertNotIn("(not installed)", line["sa-csv"])
        self.assertIn("3 tool(s)", out)

    def test_search_ranks_name_first_and_needs_all_words(self):
        names = lambda *a: [l.split()[0] for l in self.run_tool("search", *a)[1].splitlines()]
        self.assertEqual(names("csv"), ["sa-csv"])
        self.assertEqual(names("SORT"), ["sa-csv"])
        self.assertEqual(names("port"), ["sa-ports"])
        self.assertEqual(names("zip", "খোলা"), ["sa-unpack"])
        self.assertEqual(self.run_tool("search", "zip", "port")[0], 1)
        self.assertEqual(names("বাছাই"), ["sa-csv"])

    def test_show(self):
        code, out, _ = self.run_tool("show", "csv")
        self.assertEqual(code, 0)
        self.assertIn("sa-csv data.csv --stats price", out)
        self.assertEqual(json.loads(self.run_tool("--json", "show", "sa-unpack")[1])["id"], "T001")
        self.assertEqual(self.run_tool("show", "nothing")[0], 1)

    def test_bad_catalogs(self):
        for text in ("not json", '{"tools": 5}', '{"x": 1}', '{"tools": [1]}', ""):
            with open(self.catalog, "w") as f:
                f.write(text)
            code, _, err = self.run_tool()
            self.assertEqual(code, 2, text)
            self.assertNotIn("Traceback", err)
        self.assertEqual(self.run_tool(catalog=os.path.join(self.d, "none.json"))[0], 2)

    def test_terminal_escape_codes_in_catalog_are_neutralised(self):
        with open(self.catalog, "w", encoding="utf-8") as f:
            json.dump({"tools": [{"name": "sa-x", "purpose": "\x1b[31mred", "category": "C"}]}, f)
        self.assertNotIn("\x1b", self.run_tool()[1])


if __name__ == "__main__":
    unittest.main()
