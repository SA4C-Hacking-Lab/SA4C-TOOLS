import unittest
from junit_flaky_test_detector import detect
class ToolTests(unittest.TestCase):
 def test_flaky(self):
  reports={'a':'<testsuite><testcase name="t"/></testsuite>','b':'<testsuite><testcase name="t"><failure/></testcase></testsuite>'}
  self.assertEqual(len(detect(reports)),1)
if __name__ == '__main__': unittest.main()
