import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "systemd_timer_inspector.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_empty_timer(self): self.assertTrue(m.inspect(' [Timer]\n').get('issues'))
if __name__ == "__main__": unittest.main()
