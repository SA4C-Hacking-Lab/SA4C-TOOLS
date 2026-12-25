import unittest
from semver_compatibility_checker import compare,satisfies
class Tests(unittest.TestCase):
 def test_release_after_prerelease(self): self.assertGreater(compare('1.2.0','1.2.0-beta'),0)
 def test_numeric_order(self): self.assertLess(compare('1.9.0','1.10.0'),0)
 def test_constraint(self): self.assertTrue(satisfies('2.1.0','>=2.0.0'))
if __name__=='__main__': unittest.main()
