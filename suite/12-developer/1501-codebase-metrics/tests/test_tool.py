import tempfile, unittest
from pathlib import Path
from codebase_metrics import analyze
class MetricsTests(unittest.TestCase):
    def test_counts_python_and_ignores_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/"a.py").write_text("# note\n\nclass A:\n def f(self): pass\n")
            (p/"x.bin").write_bytes(b"\xff")
            r=analyze(p)
            self.assertEqual(r["files"],1)
            self.assertEqual(r["python_symbols"],{"functions":1,"classes":1})
            self.assertEqual(r["lines"]["blank"],1)
    def test_missing_path(self):
        with self.assertRaises(ValueError): analyze("/path/that/does/not/exist")
if __name__=="__main__": unittest.main()
