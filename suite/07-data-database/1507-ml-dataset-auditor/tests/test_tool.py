import tempfile,unittest
from pathlib import Path
from ml_dataset_auditor import audit
class AuditTests(unittest.TestCase):
    def test_duplicates_and_target(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"d.csv"; p.write_text("x,label\n1,A\n1,A\n2,B\n")
            r=audit(p,"label")
            self.assertEqual(r["duplicate_rows"],1); self.assertEqual(r["target"]["minority_share"],1/3)
    def test_missing_target(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"d.csv"; p.write_text("x\n1\n")
            with self.assertRaises(ValueError): audit(p,"y")
if __name__=="__main__": unittest.main()
