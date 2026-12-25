import unittest
from python_wheel_tag_inspector import inspect
class ToolTests(unittest.TestCase):
 def test_parse(self): self.assertEqual(inspect('demo-1.0-py3-none-any.whl')['platform_tag'],'any')
 def test_bad(self):
  with self.assertRaises(ValueError): inspect('bad.zip')
if __name__ == '__main__': unittest.main()
