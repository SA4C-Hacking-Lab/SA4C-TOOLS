import unittest
from csv_foreign_key_validator import validate
class Tests(unittest.TestCase):
 def test_orphan(self):
  r=validate([{'id':'1'}],[ 'id'] if False else 'id',[{'pid':'1'},{'pid':'9'}],'pid'); self.assertEqual(r['orphan_count'],1); self.assertEqual(r['orphans'][0]['row'],3)
if __name__=='__main__':unittest.main()
