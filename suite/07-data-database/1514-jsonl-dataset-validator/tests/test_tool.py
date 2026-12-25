import tempfile,unittest
from pathlib import Path
from jsonl_dataset_validator import validate_file
class Tests(unittest.TestCase):
 def test_bad_json_and_required_key(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"a.jsonl"; p.write_text('{"id":1}\n{"x":2}\nnope\n')
   r=validate_file(p,["id"]); self.assertEqual(r["records"],3); self.assertEqual(len(r["errors"]),2)
 def test_blank_lines(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"a"; p.write_text('\n{"a":1}\n')
   self.assertEqual(validate_file(p)["records"],1)
if __name__=="__main__": unittest.main()
