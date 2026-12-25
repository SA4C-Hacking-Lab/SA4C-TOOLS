import tempfile,unittest
from ini_config_auditor import inspect
class Test(unittest.TestCase):
 def test_duplicate(self):
  with tempfile.NamedTemporaryFile(mode="w+",encoding="utf8") as f:
   f.write("[x]\na=1\na=2"); f.flush(); self.assertFalse(inspect(f.name)["valid"])
if __name__=="__main__": unittest.main()
