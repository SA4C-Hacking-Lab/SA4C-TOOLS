import unittest
from graphql_operation_inventory import inventory
class InventoryTests(unittest.TestCase):
 def test_named_operations(self): self.assertEqual(inventory('query A { x } mutation B { y }')['operation_count'],2)
 def test_duplicate_names(self): self.assertEqual(inventory('query A {x} query A {y}')['duplicate_names'],['A'])
 def test_ignores_fragments(self): self.assertEqual(inventory('fragment F on X {x}')['operation_count'],0)
if __name__=='__main__': unittest.main()
