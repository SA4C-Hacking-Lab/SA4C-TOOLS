import unittest
from yaml_duplicate_key_auditor import find_duplicates
class Tests(unittest.TestCase):
 def test_duplicate_same_scope(self): self.assertEqual(find_duplicates('a: 1\na: 2'),[{'line':2,'key':'a','first_line':1}])
 def test_nested_scope(self): self.assertEqual(find_duplicates('a:\n  x: 1\nb:\n  x: 2'),[])
 def test_comments_ignored(self): self.assertEqual(find_duplicates('# a: 1\na: 1'),[])
if __name__=='__main__': unittest.main()
