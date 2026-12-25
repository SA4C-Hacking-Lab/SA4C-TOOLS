import unittest
from postgres_explain_json_report import summarize
class SummaryTests(unittest.TestCase):
 def test_seq_scan_count(self): self.assertEqual(summarize({'Plan':{'Node Type':'Seq Scan'}})['sequential_scans'],1)
 def test_nested_nodes(self): self.assertEqual(summarize({'Plan':{'Node Type':'Hash Join','Plans':[{'Node Type':'Index Scan'}]}})['node_count'],2)
 def test_empty_plan(self): self.assertEqual(summarize({})['node_count'],0)
if __name__=='__main__': unittest.main()
