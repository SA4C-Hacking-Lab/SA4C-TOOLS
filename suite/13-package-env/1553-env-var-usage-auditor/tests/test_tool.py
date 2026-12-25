import unittest
from env_var_usage_auditor import audit
class T(unittest.TestCase):
 def test_callable(self): self.assertEqual(audit([], 'API_KEY=x'), ([], ['API_KEY']))
if __name__ == "__main__": unittest.main()
