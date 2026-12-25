import tempfile, unittest
from pathlib import Path
from csv_data_profiler import profile
class ProfileTests(unittest.TestCase):
    def test_numeric_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv"; p.write_text("n,kind\n1,a\n3,b\n,a\n")
            r=profile(p)
            self.assertEqual(r["rows"],3); self.assertEqual(r["columns"]["n"]["missing"],1)
            self.assertEqual(r["columns"]["n"]["numeric"]["mean"],2)
    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv"; p.write_text("")
            with self.assertRaises(ValueError): profile(p)
if __name__=="__main__": unittest.main()
