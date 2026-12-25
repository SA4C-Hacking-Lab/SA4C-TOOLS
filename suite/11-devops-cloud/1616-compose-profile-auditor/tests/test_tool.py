import unittest
from compose_profile_auditor import inspect
class ToolTests(unittest.TestCase):
 def test_services(self): self.assertIn('web',inspect('services:\n  web:\n    image: x')['services'])
if __name__ == '__main__': unittest.main()
