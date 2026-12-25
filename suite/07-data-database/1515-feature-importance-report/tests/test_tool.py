import unittest
from feature_importance_report import summarize
class Tests(unittest.TestCase):
 def test_ranking_and_normalization(self):
  r=summarize({"b":2,"a":1}); self.assertEqual(r[0]["feature"],"b"); self.assertAlmostEqual(sum(x["share"] for x in r),1)
 def test_invalid_values(self):
  with self.assertRaises(ValueError): summarize({"x":-1})
 def test_zero_total(self):
  with self.assertRaises(ValueError): summarize({"x":0})
if __name__=="__main__": unittest.main()
