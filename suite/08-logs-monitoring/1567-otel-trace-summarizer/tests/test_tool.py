import unittest
from otel_trace_summarizer import summarize
class Tests(unittest.TestCase):
 def test_counts(self): self.assertEqual(summarize({'spans':[{'serviceName':'api','status':{'code':'ERROR'}}]})['error_spans'],1)
 def test_empty(self): self.assertEqual(summarize({'spans':[]})['span_count'],0)
if __name__=='__main__': unittest.main()
