import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "postgres_dsn_linter.py"
s=importlib.util.spec_from_file_location("tool_1585",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_module_loads(self): self.assertIsNotNone(m)
    def test_core(self): self.assertTrue(m.lint('mysql://host/db'))
if __name__ == "__main__": unittest.main()
