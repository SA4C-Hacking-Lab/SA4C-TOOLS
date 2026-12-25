import unittest
from git_change_risk import analyze
class T(unittest.TestCase):
 def test_counts_and_paths(self):
  r=analyze('diff --git a/a.py b/a.py\n+++ b/a.py\n+one\n-two\ndiff --git a/.env b/.env\n+++ b/.env\n+X')
  self.assertEqual((r['files'],r['additions'],r['deletions']),(2,2,1))
  self.assertEqual(r['risk_paths'],['.env'])
if __name__=='__main__': unittest.main()
