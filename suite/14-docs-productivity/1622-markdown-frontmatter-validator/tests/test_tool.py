import unittest
from markdown_frontmatter_validator import validate
class Tests(unittest.TestCase):
 def test_ok(self): self.assertEqual(validate('---\ntitle: Hi\ntags: [a]\n---\nbody')['issues'],[])
 def test_duplicate(self): self.assertTrue(any('duplicate' in x for x in validate('---\ntitle: A\ntitle: B\n---')['issues']))
 def test_missing_close(self): self.assertTrue(validate('---\ntitle: A')['issues'])
if __name__=='__main__':unittest.main()
