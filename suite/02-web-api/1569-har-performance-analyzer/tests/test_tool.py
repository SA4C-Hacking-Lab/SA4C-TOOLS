import unittest
from har_performance_analyzer import analyze
class Tests(unittest.TestCase):
 def test_totals(self):
  x=analyze({'log':{'entries':[{'time':12,'request':{'url':'https://example.org'},'response':{'status':200,'bodySize':100}}]}})
  self.assertEqual(x['request_count'],1); self.assertEqual(x['transfer_bytes'],100)
 def test_empty(self): self.assertEqual(analyze({'log':{'entries':[]}})['request_count'],0)
if __name__=='__main__': unittest.main()
