import unittest
from postgres_explain_summarizer import summarize
class T(unittest.TestCase):
 def test_nested_nodes(self):
  r=summarize({'Plan':{'Node Type':'Hash Join','Plans':[{'Node Type':'Seq Scan','Relation Name':'users','Plan Rows':20}]}})
  self.assertEqual(r['node_count'],2);self.assertEqual(r['sequential_scans'],1)
if __name__=='__main__':unittest.main()
