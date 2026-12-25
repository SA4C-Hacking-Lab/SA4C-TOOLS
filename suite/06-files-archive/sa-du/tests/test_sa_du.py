import json, os, subprocess, sys, tempfile, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-du")


class SaDu(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        os.mkdir(os.path.join(self.d, "big"))
        self.put("big/f", 5000)
        self.put("small", 10)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, size):
        with open(os.path.join(self.d, name), "wb") as f:
            f.write(os.urandom(size))

    def run_tool(self, *args):
        return subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True)

    def data(self, *args):
        return json.loads(self.run_tool("--json", "--apparent", *args, self.d).stdout)

    def test_sorted_and_total(self):
        out = self.data()
        self.assertEqual([i["name"] for i in out["items"]], ["big", "small"])
        self.assertEqual(out["total_bytes"], 5010)

    def test_top_keeps_full_total(self):
        out = self.data("-n", "1")
        self.assertEqual(len(out["items"]), 1)
        self.assertEqual(out["total_bytes"], 5010)

    def test_symlink_not_followed(self):
        os.symlink("big", os.path.join(self.d, "link"))
        sizes = {i["name"]: i["bytes"] for i in self.data()["items"]}
        self.assertEqual(sizes["link"], 3)

    def test_disk_usage_and_text(self):
        r = self.run_tool(self.d)
        self.assertEqual(r.returncode, 0)
        self.assertIn("total", r.stdout)

    def test_errors(self):
        self.assertEqual(self.run_tool(os.path.join(self.d, "no")).returncode, 2)
        self.assertEqual(self.run_tool("-n", "-1").returncode, 2)


if __name__ == "__main__":
    unittest.main()
