import unittest
from oci_layer_size_analyzer import analyze
class AnalyzeTests(unittest.TestCase):
 def test_total(self): self.assertEqual(analyze({'layers':[{'size':10},{'size':20}]})['known_total_bytes'],30)
 def test_unknown(self): self.assertEqual(analyze({'layers':[{}]})['unknown_size_layers'],1)
 def test_empty(self): self.assertEqual(analyze({})['layer_count'],0)
if __name__=='__main__': unittest.main()
