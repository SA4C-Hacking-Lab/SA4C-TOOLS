import unittest
from markdown_link_auditor import audit
class Tests(unittest.TestCase):
 def test_extract_and_duplicates(self):
  r=audit("[a](https://x) ![b](img.png) [c](https://x)")
  self.assertEqual(r["link_count"],3); self.assertEqual(r["duplicate_destinations"],["https://x"])
 def test_no_links(self): self.assertEqual(audit("plain text")["link_count"],0)
if __name__=="__main__": unittest.main()
