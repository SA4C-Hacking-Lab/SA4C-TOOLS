import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "github_actions_permission_auditor.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_missing_permissions(self): self.assertEqual(m.audit('name: CI\non: push\njobs: {}')[0]['severity'],'HIGH')
if __name__ == "__main__": unittest.main()
