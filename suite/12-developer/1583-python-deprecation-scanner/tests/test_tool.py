import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "python_deprecation_scanner.py"
s=importlib.util.spec_from_file_location("tool_1583",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_module_loads(self): self.assertIsNotNone(m)
    def test_core(self): self.assertTrue(m.scan('import imp\n'))
if __name__ == "__main__": unittest.main()
