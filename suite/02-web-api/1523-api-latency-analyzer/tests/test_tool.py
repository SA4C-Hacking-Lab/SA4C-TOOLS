import unittest
from api_latency_analyzer import analyze
class T(unittest.TestCase):
 def test_percentiles_and_errors(self):
  r=analyze([{'duration_ms':'10','status':'200'},{'duration_ms':'20','status':'500'},{'duration_ms':'30','status':'200'}])
  self.assertEqual(r['samples'],3); self.assertEqual(r['p50_ms'],20); self.assertAlmostEqual(r['error_rate'],1/3)
if __name__=='__main__':unittest.main()
