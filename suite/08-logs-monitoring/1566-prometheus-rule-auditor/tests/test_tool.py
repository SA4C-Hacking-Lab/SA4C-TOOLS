import unittest
from prometheus_rule_auditor import audit
class Tests(unittest.TestCase):
 def test_missing_expr(self): self.assertIn('missing expr',[x['issue'] for x in audit('- alert: HighCPU\n  labels:\n    severity: page')])
 def test_complete_rule(self): self.assertEqual(audit('- alert: HighCPU\n  expr: up == 0\n  labels:\n    severity: page'),[])
if __name__=='__main__': unittest.main()
