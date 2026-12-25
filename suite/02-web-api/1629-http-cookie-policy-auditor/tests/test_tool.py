import unittest
from http_cookie_policy_auditor import audit
class Tests(unittest.TestCase):
 def test_secure_cookie(self): self.assertEqual(audit('sid=x; Secure; HttpOnly; SameSite=Lax')['issues'],[])
 def test_missing(self): self.assertEqual(len(audit('sid=x')['issues']),3)
if __name__=='__main__':unittest.main()
