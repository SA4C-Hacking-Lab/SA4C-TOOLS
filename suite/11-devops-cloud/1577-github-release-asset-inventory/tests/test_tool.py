import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1] / "github_release_asset_inventory.py"
s=importlib.util.spec_from_file_location("tool",P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Tests(unittest.TestCase):
    def test_smoke(self):
        self.assertIsNotNone(m)
    def test_inventory_empty(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d: self.assertEqual(m.inventory(d)['file_count'],0)
if __name__ == "__main__": unittest.main()
