import unittest
from yaml_structure_checker import inspect
class T(unittest.TestCase):
 def test_balanced(self): self.assertEqual(inspect('a: [1, 2]'), [])
 def test_tab(self): self.assertTrue(inspect('\tkey: value'))
if __name__ == "__main__": unittest.main()
