import unittest
from dockerfile_policy_checker import inspect
class T(unittest.TestCase):
 def test_user_finding(self): self.assertTrue(any('USER' in x for x in inspect('FROM python:3.12\n')))
if __name__ == "__main__": unittest.main()
