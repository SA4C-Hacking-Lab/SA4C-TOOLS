import unittest
from linux_journal_analyzer import analyze
class Tests(unittest.TestCase):
 def test_counts_levels_and_services(self):
  r=analyze("Dec 1 app[12]: warning disk\nDec 1 sshd[3]: err failed\n")
  self.assertEqual(r["severity_counts"]["warning"],1); self.assertEqual(r["services"]["app"],1)
 def test_empty(self): self.assertEqual(analyze("")["lines"],0)
if __name__=="__main__": unittest.main()
