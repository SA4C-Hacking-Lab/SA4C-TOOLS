import unittest
from url_list_normalizer import normalize
class T(unittest.TestCase):
 def test_deduplicate(self): self.assertEqual(normalize(['HTTPS://EXAMPLE.COM','https://example.com/']),['https://example.com/'])
if __name__ == "__main__": unittest.main()
