import unittest
from source_license_header_checker import has_header
class Tests(unittest.TestCase):
 def test_header(self): self.assertTrue(has_header('# SPDX-License-Identifier: MIT\nprint(1)','SPDX-License-Identifier:'))
 def test_missing(self): self.assertFalse(has_header('print(1)','SPDX-License-Identifier:'))
if __name__=='__main__': unittest.main()
