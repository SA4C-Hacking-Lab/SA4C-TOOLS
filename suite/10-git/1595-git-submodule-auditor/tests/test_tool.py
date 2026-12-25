import tempfile,unittest
from git_submodule_auditor import audit
class Test(unittest.TestCase):
 def test_missing_url(self):
  with tempfile.NamedTemporaryFile(mode="w+",encoding="utf8") as f:
   f.write('[submodule "x"]\npath=lib/x'); f.flush(); self.assertTrue(audit(f.name))
if __name__=="__main__": unittest.main()
