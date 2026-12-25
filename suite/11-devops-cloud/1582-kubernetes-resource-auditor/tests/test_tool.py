import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "kubernetes_resource_auditor.py"
s=importlib.util.spec_from_file_location("tool_1582",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_module_loads(self): self.assertIsNotNone(m)
    def test_core(self): self.assertIsInstance(m.audit('apiVersion: v1\nkind: Pod\nspec: {}'),list)
if __name__ == "__main__": unittest.main()
