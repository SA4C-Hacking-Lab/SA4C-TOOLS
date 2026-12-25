import tempfile,unittest
from pathlib import Path
from junit_test_suite_trend import compare
class Tests(unittest.TestCase):
 def test_delta(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a.xml'; b=Path(d)/'b.xml'; a.write_text('<testsuite name="unit" tests="1" time="1.0"/>'); b.write_text('<testsuite name="unit" tests="1" time="1.5"/>'); self.assertEqual(compare(a,b)['unit']['duration_delta'],0.5)
if __name__=='__main__':unittest.main()
