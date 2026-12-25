import unittest
from git_commit_message_linter import lint
class LintTests(unittest.TestCase):
 def test_valid(self): self.assertTrue(lint('feat(api): add endpoint')['valid'])
 def test_bad_header(self): self.assertFalse(lint('added endpoint')['valid'])
 def test_length(self): self.assertTrue(any('exceeds' in x for x in lint('fix: '+('x'*20),10)['issues']))
if __name__=='__main__': unittest.main()
