import unittest
from log_redactor import redact
class T(unittest.TestCase):
 def test_redacts_sensitive_values(self):
  s=redact('token=abc123 user@example.com')
  self.assertNotIn('abc123',s);self.assertNotIn('user@example.com',s)
if __name__=='__main__':unittest.main()
