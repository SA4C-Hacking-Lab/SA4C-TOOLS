import unittest
from containerfile_auditor import audit
class ContainerAuditTests(unittest.TestCase):
    def test_flags_multiple_risks(self):
        findings=audit("FROM alpine:latest\nUSER root\nENV API_TOKEN=abc\n")
        self.assertEqual({x["rule"] for x in findings},{"unpinned-base-image","root-user","possible-secret-build-arg"})
    def test_ignores_comments(self): self.assertEqual(audit("# USER root\n"),[])
if __name__=="__main__": unittest.main()
