import tempfile,unittest
from oci_layout_inspector import inspect
class Test(unittest.TestCase):
 def test_missing_layout(self):
  with tempfile.TemporaryDirectory() as d: self.assertIn("missing oci-layout",inspect(d))
if __name__=="__main__": unittest.main()
