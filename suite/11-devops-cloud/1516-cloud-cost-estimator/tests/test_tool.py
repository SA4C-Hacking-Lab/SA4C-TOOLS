import unittest
from cloud_cost_estimator import estimate
class Tests(unittest.TestCase):
 def test_total(self):
  r=estimate([{"name":"compute","quantity":10,"unit_price":.2},{"name":"storage","quantity":5,"unit_price":.1}])
  self.assertAlmostEqual(r["estimated_total"],2.5)
 def test_negative_rejected(self):
  with self.assertRaises(ValueError): estimate([{"quantity":-1,"unit_price":2}])
 def test_non_list_rejected(self):
  with self.assertRaises(ValueError): estimate({})
if __name__=="__main__": unittest.main()
