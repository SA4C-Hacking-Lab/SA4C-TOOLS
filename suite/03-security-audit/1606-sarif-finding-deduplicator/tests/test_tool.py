import unittest
from sarif_finding_deduplicator import deduplicate
class DedupTests(unittest.TestCase):
 def test_duplicate_fingerprint(self):
  x={'runs':[{'results':[{'partialFingerprints':{'x':'1'}},{'partialFingerprints':{'x':'1'}}]}]}
  self.assertEqual(deduplicate(x)['removed_count'],1)
 def test_distinct_results(self): self.assertEqual(deduplicate({'runs':[{'results':[{'ruleId':'a'},{'ruleId':'b'}]}]})['remaining_count'],2)
 def test_empty(self): self.assertEqual(deduplicate({'runs':[]})['remaining_count'],0)
if __name__=='__main__': unittest.main()
