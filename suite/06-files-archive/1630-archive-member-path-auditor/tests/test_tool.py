import tempfile,unittest,zipfile
from pathlib import Path
from archive_member_path_auditor import audit
class Tests(unittest.TestCase):
 def test_traversal(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'x.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('../escape.txt','x')
   self.assertEqual(audit(p)['finding_count'],1)
if __name__=='__main__':unittest.main()
