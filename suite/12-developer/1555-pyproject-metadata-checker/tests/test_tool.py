import unittest
from pyproject_metadata_checker import inspect
class T(unittest.TestCase):
 def test_complete(self): self.assertEqual(inspect({'project':{'name':'x','version':'1','description':'x'},'build-system':{}}),[])
if __name__ == "__main__": unittest.main()
