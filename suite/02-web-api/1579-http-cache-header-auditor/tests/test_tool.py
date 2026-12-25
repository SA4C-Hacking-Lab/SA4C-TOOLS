import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "http_cache_header_auditor.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_absent_cache_control(self): self.assertTrue(m.audit({}))
if __name__ == "__main__": unittest.main()
