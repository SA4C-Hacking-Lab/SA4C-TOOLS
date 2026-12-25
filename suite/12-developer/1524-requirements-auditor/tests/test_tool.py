import unittest
from requirements_auditor import audit
class T(unittest.TestCase):
 def test_unpinned_duplicate_and_url(self):
  r=audit('requests\nRequests>=2\nthing @ https://example.invalid/x')
  self.assertEqual({x['rule'] for x in r},{'unpinned','duplicate','direct_reference'})
if __name__=='__main__':unittest.main()
