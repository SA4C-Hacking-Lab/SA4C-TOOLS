import unittest
from npm_lockfile_inspector import inspect
class T(unittest.TestCase):
 def test_counts(self): self.assertEqual(inspect({'lockfileVersion':3,'packages':{'':{},'x':{}}})['packageEntries'],2)
if __name__ == "__main__": unittest.main()
