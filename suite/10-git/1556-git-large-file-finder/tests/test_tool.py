import unittest
from git_large_file_finder import find
class T(unittest.TestCase):
 def test_empty(self): self.assertEqual(find([],1),[])
if __name__ == "__main__": unittest.main()
