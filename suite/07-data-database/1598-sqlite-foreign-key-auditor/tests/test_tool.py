import sqlite3,tempfile,unittest
from sqlite_foreign_key_auditor import audit
class Test(unittest.TestCase):
 def test_empty_database(self):
  with tempfile.NamedTemporaryFile() as f: self.assertEqual(audit(f.name)["foreign_key_counts"],{})
if __name__=="__main__": unittest.main()
