import unittest
from data_privacy_scanner import scan_rows
class Tests(unittest.TestCase):
 def test_email_detected_without_value(self):
  x=scan_rows([{'contact':'person@example.org'}]); self.assertEqual(x[0]['type'],'email'); self.assertNotIn('value',x[0])
 def test_empty(self): self.assertEqual(scan_rows([{'x':'ordinary text'}]),[])
if __name__=='__main__': unittest.main()
