import tempfile,unittest
from junit_report_summarizer import summarize
class Test(unittest.TestCase):
 def test_counts(self):
  with tempfile.NamedTemporaryFile(mode="w+",encoding="utf8") as f:
   f.write('<testsuite tests="2" failures="1" errors="0" skipped="0"/>'); f.flush(); self.assertEqual(summarize(f.name)["passed_estimate"],1)
if __name__=="__main__": unittest.main()
