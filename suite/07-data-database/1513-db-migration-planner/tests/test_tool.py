import unittest
from db_migration_planner import plan
class Tests(unittest.TestCase):
 def test_add_remove_and_alter(self):
  r=plan({"users":{"id":"int","name":"text"}},{"users":{"id":"bigint","email":"text"},"logs":{"id":"int"}})
  actions={x["action"] for x in r}
  self.assertTrue({"review_alter_column","review_drop_column","add_column","create_table"}<=actions)
 def test_bad_definition(self):
  with self.assertRaises(ValueError): plan({"t":[]},{"t":{}})
if __name__=="__main__": unittest.main()
