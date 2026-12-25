import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "python_wheel_metadata_inspector.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_metadata_missing(self):
        import tempfile, zipfile
        with tempfile.NamedTemporaryFile(suffix='.whl') as f:
            with zipfile.ZipFile(f.name,'w') as z: z.writestr('x.txt','x')
            with self.assertRaises(ValueError): m.inspect(f.name)
if __name__ == "__main__": unittest.main()
