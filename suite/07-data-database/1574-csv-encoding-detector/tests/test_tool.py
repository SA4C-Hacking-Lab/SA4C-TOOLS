import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "csv_encoding_detector.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_utf8_bom(self): self.assertEqual(m.detect(b'\xef\xbb\xbfabc')['encoding'],'utf-8-sig')
if __name__ == "__main__": unittest.main()
