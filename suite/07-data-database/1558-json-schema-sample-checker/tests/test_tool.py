import unittest
from json_schema_sample_checker import valid
class T(unittest.TestCase):
 def test_required(self): self.assertTrue(valid({}, {'type':'object','required':['id']}))
if __name__ == "__main__": unittest.main()
