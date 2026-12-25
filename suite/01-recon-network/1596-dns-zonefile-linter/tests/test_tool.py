import tempfile,unittest
from dns_zonefile_linter import lint
class Test(unittest.TestCase):
 def test_missing_rdata(self):
  with tempfile.NamedTemporaryFile(mode="w+",encoding="utf8") as f:
   f.write('example.test. 60 IN A'); f.flush(); self.assertTrue(lint(f.name))
if __name__=="__main__": unittest.main()
