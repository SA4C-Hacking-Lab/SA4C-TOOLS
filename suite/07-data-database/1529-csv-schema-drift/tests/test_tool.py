import unittest
from csv_schema_drift import compare
class T(unittest.TestCase):
 def test_drift(self):
  r=compare({'id':'integer','name':'string'},{'id':'string','active':'boolean'})
  self.assertEqual(r['added'],['active']);self.assertEqual(r['removed'],['name']);self.assertIn('id',r['type_changed'])
if __name__=='__main__':unittest.main()
