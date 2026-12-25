import unittest
from ansible_inventory_validator import validate
class Test(unittest.TestCase):
 def test_unknown_child(self): self.assertTrue(validate({"all":{"children":["missing"]}}))
if __name__=="__main__": unittest.main()
