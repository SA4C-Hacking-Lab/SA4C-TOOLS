import unittest
from postgres_pool_estimator import estimate
class ToolTests(unittest.TestCase):
 def test_budget(self): self.assertTrue(estimate(100,10,2,2,20)['within_budget'])
 def test_over(self): self.assertFalse(estimate(50,5,2,2,20)['within_budget'])
if __name__ == '__main__': unittest.main()
