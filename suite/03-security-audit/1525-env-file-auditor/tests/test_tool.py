import unittest
from env_file_auditor import audit
class T(unittest.TestCase):
 def test_never_returns_values(self):
  r=audit('TOKEN=secret\nTOKEN=other\nBAD LINE',0o644)
  self.assertEqual({x['rule'] for x in r},{'duplicate_key','malformed','permissive_mode'})
  self.assertNotIn('secret',str(r))
if __name__=='__main__':unittest.main()
