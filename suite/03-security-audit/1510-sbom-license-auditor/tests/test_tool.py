import unittest
from sbom_license_auditor import audit
class SBOMTests(unittest.TestCase):
    def test_missing_duplicate_and_review_license(self):
        d={"components":[{"name":"a","version":"1","licenses":[{"license":{"id":"MIT"}}]},{"name":"a","version":"1"},{"name":"b","version":"2","licenses":[{"license":{"id":"AGPL-3.0-only"}}]}]}
        r=audit(d); rules={x["rule"] for x in r["findings"]}
        self.assertTrue({"duplicate-component","missing-license","license-review-required"}<=rules)
    def test_rejects_unknown_format(self):
        with self.assertRaises(ValueError): audit({"items":[]})
if __name__=="__main__": unittest.main()
