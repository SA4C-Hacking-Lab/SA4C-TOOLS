import unittest
from k8s_secret_reference_auditor import audit
class AuditTests(unittest.TestCase):
 def test_secret_name(self): self.assertEqual(audit('secretName: app-secret')['reference_count'],1)
 def test_secret_key_ref(self): self.assertEqual(audit('secretKeyRef:' + chr(10) + '  name: db-secret')['references'][0]['name'],'db-secret')
 def test_no_secret_values_returned(self): self.assertFalse(audit('secretName: x')['values_exposed'])
if __name__=='__main__': unittest.main()
