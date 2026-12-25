import tempfile,unittest
from pathlib import Path
from git_lfs_pointer_auditor import inspect
class Tests(unittest.TestCase):
 def test_valid(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'p'; p.write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+'a'*64+'\nsize 42\n'); self.assertTrue(inspect(p)['valid'])
 def test_invalid(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'p'; p.write_text('version https://git-lfs.github.com/spec/v1\nwrong'); self.assertFalse(inspect(p)['valid'])
if __name__=='__main__': unittest.main()
