import unittest
from graphql_schema_inspector import inspect_sdl
class Tests(unittest.TestCase):
 def test_valid_query(self): self.assertEqual(inspect_sdl("type Query { hello: String }"),[])
 def test_missing_query(self): self.assertIn("missing Query root type",inspect_sdl("type User { id: ID }"))
 def test_duplicate_type(self): self.assertTrue(any("duplicate type" in x for x in inspect_sdl("type Query { x: Int } type Query { y: Int }")))
if __name__=="__main__": unittest.main()
