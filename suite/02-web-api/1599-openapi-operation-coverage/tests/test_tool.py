import unittest
from openapi_operation_coverage import coverage
class Test(unittest.TestCase):
 def test_missing_operation(self): self.assertEqual(len(coverage({"paths":{"/a":{"get":{}}}},[])["missing_from_inventory"]),1)
if __name__=="__main__": unittest.main()
