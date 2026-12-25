import unittest
from nginx_config_auditor import audit
class T(unittest.TestCase):
 def test_detects_risky_settings(self):
  r=audit('server_tokens on;\nlisten 0.0.0.0:80;')
  self.assertIn('server_tokens',[x['rule'] for x in r])
  self.assertIn('broad_listen',[x['rule'] for x in r])
if __name__=='__main__': unittest.main()
