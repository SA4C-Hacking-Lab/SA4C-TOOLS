import unittest
from terraform_policy_auditor import audit
class Tests(unittest.TestCase):
 def test_public_ingress_and_delete(self):
  p={"resource_changes":[{"address":"aws_security_group.web","change":{"actions":["update"],"after":{"ingress":[{"cidr_blocks":["0.0.0.0/0"]}]}}},{"address":"aws_db.instance","change":{"actions":["delete"],"after":None}}]}
  rules={x["rule"] for x in audit(p)}
  self.assertEqual(rules,{"public-ingress","resource-deletion"})
 def test_bad_plan(self):
  with self.assertRaises(ValueError): audit([])
if __name__=="__main__": unittest.main()
