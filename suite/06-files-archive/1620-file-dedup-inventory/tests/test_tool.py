import unittest, tempfile
from pathlib import Path
from file_dedup_inventory import inventory
class ToolTests(unittest.TestCase):
 def test_duplicates(self):
  with tempfile.TemporaryDirectory() as d:
   Path(d,'a').write_text('same')
   Path(d,'b').write_text('same')
   self.assertEqual(len(inventory(d)),1)
if __name__ == '__main__': unittest.main()
