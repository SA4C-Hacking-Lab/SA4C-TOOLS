import unittest
from http_date_header_checker import validate
class ToolTests(unittest.TestCase):
 def test_valid(self): self.assertTrue(validate('Sun, 06 Nov 1994 08:49:37 GMT')['valid'])
 def test_invalid(self): self.assertFalse(validate('yesterday')['valid'])
if __name__ == '__main__': unittest.main()
