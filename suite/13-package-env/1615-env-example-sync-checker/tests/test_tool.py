import unittest
from env_example_sync_checker import compare
class ToolTests(unittest.TestCase):
 def test_sync(self): self.assertTrue(compare('A=secret','A=')['synchronized'])
 def test_missing(self): self.assertIn('B',compare('A=1\nB=2','A=')['missing_from_example'])
if __name__ == '__main__': unittest.main()
