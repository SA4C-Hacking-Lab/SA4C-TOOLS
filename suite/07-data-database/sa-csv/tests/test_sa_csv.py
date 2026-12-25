import os, subprocess, sys, unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "sa-csv")
DATA = '\ufeffname,age,city\nRina,30,Dhaka\n"Karim, A",9,খুলনা\nMitu,,Dhaka\n'


class SaCsv(unittest.TestCase):
    def run_tool(self, *args, data=DATA):
        r = subprocess.run([sys.executable, TOOL, "-", *args], input=data.encode("utf-8"),
                           capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, r.stdout.decode("utf-8")

    def lines(self, *args):
        return self.run_tool(*args)[1].splitlines()

    def test_names_with_bom(self):
        self.assertEqual(self.lines("--names"), ["name", "age", "city"])

    def test_numeric_sort_empty_last(self):
        self.assertEqual(self.lines("-s", "age", "-c", "age"), ["age", "9", "30", '""'])
        self.assertEqual(self.lines("-s", "age", "-r", "-c", "age"), ["age", "30", "9", '""'])

    def test_where_and_columns(self):
        self.assertEqual(self.lines("-w", "city=Dhaka", "-w", "name~RI", "-c", "name"), ["name", "Rina"])
        self.assertEqual(len(self.lines("-w", "city!=Dhaka")), 2)

    def test_quoting_and_unicode(self):
        self.assertIn('"Karim, A",9,খুলনা', self.lines())

    def test_stats(self):
        out = self.lines("--stats", "age")
        self.assertIn("sum: 39", out)
        self.assertIn("empty: 1", out)
        self.assertNotIn("sum", "".join(self.lines("--stats", "city")))

    def test_errors(self):
        self.assertEqual(self.run_tool("-c", "nope")[0], 2)
        self.assertEqual(self.run_tool(data="a,b\n1\n")[0], 2)
        self.assertEqual(self.run_tool(data="a,a\n")[0], 2)
        self.assertEqual(self.run_tool(data="")[0], 2)
        self.assertEqual(self.run_tool("-n", "-1")[0], 2)


if __name__ == "__main__":
    unittest.main()
