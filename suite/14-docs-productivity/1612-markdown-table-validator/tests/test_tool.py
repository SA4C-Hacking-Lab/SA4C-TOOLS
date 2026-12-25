import unittest
from markdown_table_validator import validate
class ToolTests(unittest.TestCase):
 def test_valid_table(self): self.assertTrue(validate('| A | B |\n|---|---|\n|1|2|')['valid'])
 def test_bad_width(self): self.assertFalse(validate('| A | B |\n|---|---|\n|1|')['valid'])
if __name__ == '__main__': unittest.main()
