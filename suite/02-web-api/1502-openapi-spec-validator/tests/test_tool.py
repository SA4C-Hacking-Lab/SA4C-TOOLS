import unittest
from openapi_spec_validator import validate
class OpenAPITests(unittest.TestCase):
    def test_valid_minimal_document(self):
        d={"openapi":"3.1.0","info":{"title":"Demo","version":"1"},"paths":{"/x":{"get":{"operationId":"getX","responses":{"200":{"description":"ok"}}}}}}
        self.assertEqual(validate(d),[])
    def test_duplicate_operation_ids(self):
        d={"openapi":"3.1.0","info":{"title":"D","version":"1"},"paths":{"/a":{"get":{"operationId":"same","responses":{"200":{}}}},"/b":{"post":{"operationId":"same","responses":{"201":{}}}}}}
        self.assertTrue(any("duplicate operationId" in e for e in validate(d)))
    def test_rejects_bad_root(self): self.assertTrue(validate([]))
if __name__=="__main__": unittest.main()
