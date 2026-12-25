import unittest
from python_requirements_lock_diff import compare
class Tests(unittest.TestCase):
 def test_diff(self):
  r=compare('a==1\nb==2','a==2\nc==3'); self.assertEqual(r['added'],{'c':'3'}); self.assertEqual(r['removed'],{'b':'2'}); self.assertEqual(r['changed']['a']['to'],'2')
if __name__=='__main__':unittest.main()
