import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "sqlite_query_plan_checker.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_reject_write_query(self):
        with self.assertRaises(ValueError): m.explain(':memory:','DELETE FROM x')
if __name__ == "__main__": unittest.main()
