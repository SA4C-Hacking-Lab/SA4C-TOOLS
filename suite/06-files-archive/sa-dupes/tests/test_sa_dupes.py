import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-dupes")


class SaDupes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, data):
        path = os.path.join(self.d, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def run_tool(self, *args):
        r = subprocess.run([sys.executable, TOOL, "--json", *args, self.d], capture_output=True, text=True)
        return r.returncode, json.loads(r.stdout)

    def test_finds_duplicates(self):
        self.put("a", b"same")
        self.put("s/b", b"same")
        self.put("c", b"diff")
        code, out = self.run_tool()
        self.assertEqual(code, 1)
        self.assertEqual(len(out["groups"][0]["files"]), 2)
        self.assertEqual(out["extra_bytes"], 4)

    def test_same_head_different_tail(self):
        self.put("a", b"x" * 5000 + b"1")
        self.put("b", b"x" * 5000 + b"2")
        self.assertEqual(self.run_tool()[0], 0)

    def test_links_not_counted(self):
        a = self.put("a", b"data")
        os.symlink(a, os.path.join(self.d, "soft"))
        try:
            os.link(a, os.path.join(self.d, "hard"))
        except OSError:
            pass
        self.assertEqual(self.run_tool()[0], 0)

    def test_filters(self):
        self.put("a", b"same")
        self.put("skip/b", b"same")
        self.put("e1", b"")
        self.put("e2", b"")
        self.assertEqual(self.run_tool("-x", "skip")[0], 0)
        self.assertEqual(self.run_tool("-x", "skip", "-m", "0")[0], 1)

    def test_read_only(self):
        a, b = self.put("a", b"same"), self.put("b", b"same")
        self.run_tool()
        self.assertTrue(os.path.isfile(a) and os.path.isfile(b))

    def test_same_root_twice(self):
        self.put("a", b"one")
        self.assertEqual(self.run_tool(self.d)[0], 0)

    def test_bad_directory(self):
        r = subprocess.run([sys.executable, TOOL, os.path.join(self.d, "no")], capture_output=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
