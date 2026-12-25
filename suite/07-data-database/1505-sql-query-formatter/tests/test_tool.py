import unittest
from sql_query_formatter import format_sql
class SQLTests(unittest.TestCase):
    def test_keyword_and_string_preservation(self):
        out=format_sql("select 'from x' as v from t where a=1")
        self.assertIn("'from x'",out); self.assertIn("SELECT",out); self.assertIn("WHERE",out)
    def test_empty_rejected(self):
        with self.assertRaises(ValueError): format_sql(" ")
if __name__=="__main__": unittest.main()
