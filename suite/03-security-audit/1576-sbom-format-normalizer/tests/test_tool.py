import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "sbom_format_normalizer.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_normalize(self): self.assertEqual(m.normalize({'components':[{'name':'a'}]})['component_count'],1)
if __name__ == "__main__": unittest.main()
