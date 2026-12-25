import unittest
from nginx_upstream_config_auditor import audit
class UpstreamTests(unittest.TestCase):
 def test_valid(self): self.assertEqual(audit('upstream app { server 127.0.0.1:8000; }')['issues'],[])
 def test_empty(self): self.assertTrue(audit('upstream app { }')['issues'])
 def test_duplicate_server(self): self.assertTrue(any('duplicate server' in x for x in audit('upstream app { server a; server a; }')['issues']))
if __name__=='__main__': unittest.main()
