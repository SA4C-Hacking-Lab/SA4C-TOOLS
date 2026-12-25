import unittest
from semver_range_explainer import explain
class Tests(unittest.TestCase):
 def test_caret(self): self.assertEqual(explain('^1.2.3')['terms'][0]['operator'],'^')
 def test_invalid(self): self.assertFalse(explain('^x.y')['valid_syntax'])
if __name__=='__main__':unittest.main()
