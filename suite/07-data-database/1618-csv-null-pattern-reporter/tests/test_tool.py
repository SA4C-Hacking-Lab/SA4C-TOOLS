import unittest
from csv_null_pattern_reporter import report
class ToolTests(unittest.TestCase):
 def test_counts(self): self.assertEqual(report('a,b\n,NA\n1,2')['columns']['a']['empty'],1)
if __name__ == '__main__': unittest.main()
