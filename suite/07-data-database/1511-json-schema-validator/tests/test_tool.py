import unittest
from json_schema_validator import validate
class Tests(unittest.TestCase):
 def test_nested_required_and_type(self):
  s={"type":"object","required":["name"],"properties":{"name":{"type":"string"},"age":{"type":"integer","minimum":0}}}
  self.assertEqual(validate({"name":"A","age":4},s),[])
  self.assertTrue(validate({"age":"x"},s))
 def test_array_items(self):
  self.assertTrue(validate([1,"x"],{"type":"array","items":{"type":"integer"}}))
 def test_bool_not_integer(self):
  self.assertTrue(validate(True,{"type":"integer"}))
if __name__=="__main__": unittest.main()
