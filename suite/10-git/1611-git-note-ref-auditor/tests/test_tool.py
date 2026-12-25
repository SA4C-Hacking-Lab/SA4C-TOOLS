import unittest
from unittest.mock import patch
from git_note_ref_auditor import inventory
class ToolTests(unittest.TestCase):
 def test_empty_inventory(self):
  with patch('git_note_ref_auditor.subprocess.run') as run:
   run.return_value.returncode=0; run.return_value.stdout=''
   self.assertEqual(inventory(), [])
if __name__ == '__main__': unittest.main()
