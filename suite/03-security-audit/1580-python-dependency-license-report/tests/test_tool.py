import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "python_dependency_license_report.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_report_shape(self): self.assertIn('distribution_count',m.report())
if __name__ == "__main__": unittest.main()
