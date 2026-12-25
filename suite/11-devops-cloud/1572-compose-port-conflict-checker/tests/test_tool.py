import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "compose_port_conflict_checker.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_duplicate_port(self): self.assertEqual(len(m.check('ports:\n - "8080:80"\n - "8080:81"')),1)
if __name__ == "__main__": unittest.main()
