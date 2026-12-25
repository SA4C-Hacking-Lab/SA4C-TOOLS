import unittest
from sha256_manifest_tool import digest
class T(unittest.TestCase):
 def test_digest(self):
  import tempfile,pathlib
  with tempfile.NamedTemporaryFile() as f:
   f.write(b'abc'); f.flush(); self.assertEqual(digest(f.name),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
if __name__ == "__main__": unittest.main()
