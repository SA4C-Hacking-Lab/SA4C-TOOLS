import unittest
from pem_bundle_inspector import inspect
class PemTests(unittest.TestCase):
 def test_valid_block(self): self.assertTrue(inspect('-----BEGIN TEST-----\nYQ==\n-----END TEST-----')['blocks'][0]['base64_valid'])
 def test_unclosed(self): self.assertTrue(inspect('-----BEGIN TEST-----\nYQ==')['issues'])
 def test_no_private_material(self): self.assertFalse(inspect('')['private_key_contents_returned'])
if __name__=='__main__': unittest.main()
