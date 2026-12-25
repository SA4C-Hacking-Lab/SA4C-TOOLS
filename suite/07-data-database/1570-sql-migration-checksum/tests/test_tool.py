import tempfile,unittest
from pathlib import Path
from sql_migration_checksum import build,verify
class Tests(unittest.TestCase):
 def test_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); (p/'001.sql').write_text('select 1;'); m=build([p/'001.sql']); self.assertEqual(verify(m,p)[0]['status'],'ok')
 def test_changed(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); f=p/'001.sql'; f.write_text('a'); m=build([f]); f.write_text('b'); self.assertEqual(verify(m,p)[0]['status'],'changed')
if __name__=='__main__': unittest.main()
