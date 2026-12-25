import unittest
from shell_script_policy_checker import audit
class Tests(unittest.TestCase):
 def test_eval(self): self.assertEqual(audit('eval "$CMD"')[0]['rule'],'eval usage')
 def test_comment_ignored(self): self.assertEqual(audit('# eval "$x"'),[])
if __name__=='__main__': unittest.main()
