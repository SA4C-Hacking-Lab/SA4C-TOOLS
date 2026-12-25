import unittest
from kubernetes_manifest_auditor import audit
class K8sTests(unittest.TestCase):
    def test_pod_risks(self):
        d={"kind":"Pod","spec":{"hostNetwork":True,"containers":[{"name":"app","securityContext":{"privileged":True,"runAsUser":0}}],"volumes":[{"name":"host","hostPath":{"path":"/tmp"}}]}}
        rules={x["rule"] for x in audit(d)}
        self.assertTrue({"host-network","privileged-container","root-container","host-path-volume","missing-resource-limits"}<=rules)
    def test_non_workload(self): self.assertEqual(audit({"kind":"Service"} )[0]["rule"],"unsupported-kind")
    def test_bad_root(self):
        with self.assertRaises(ValueError): audit([])
if __name__=="__main__": unittest.main()
