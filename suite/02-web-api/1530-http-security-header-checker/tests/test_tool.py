import unittest
from http_security_header_checker import check
class T(unittest.TestCase):
 def test_missing_and_present(self):
  r=check('Content-Security-Policy: default-src self\nX-Content-Type-Options: nosniff')
  self.assertIn('content-security-policy',r['present']);self.assertIn('strict-transport-security',[x['header'] for x in r['missing']])
if __name__=='__main__':unittest.main()
