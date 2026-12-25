import unittest
from cloud_init_config_auditor import audit
class Tests(unittest.TestCase):
 def test_flags_password_auth(self): self.assertIn('ssh_pwauth enabled',audit('ssh_pwauth: true'))
 def test_secure_explicit_values(self): self.assertEqual(audit('ssh_pwauth: false\ndisable_root: true'),[])
if __name__=='__main__': unittest.main()
