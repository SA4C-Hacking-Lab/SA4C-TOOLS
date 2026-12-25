import subprocess,sys,unittest,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from markdown_reference_auditor.__main__ import audit
class Tests(unittest.TestCase):
 def test_help_footer(self):
  p=subprocess.run([sys.executable,"-m","markdown_reference_auditor","--help"],capture_output=True,text=True,cwd=pathlib.Path(__file__).resolve().parents[1])
  self.assertEqual(p.returncode,0,p.stderr)
  self.assertIn("This package 📦 was created by  Liton Islam.",p.stdout)
  self.assertIn("👑👑👑👑SA4C👑👑👑👑👑",p.stdout)
  self.assertIn("🔥 Satanism Anhilation 🔥",p.stdout)
 def test_unresolved_reference(self):
  self.assertFalse(audit('[intro][missing]')['ok'])
 def test_duplicate_definition(self):
  self.assertEqual(len(audit('[x]: a\n[x]: b')['duplicate_definitions']),1)
if __name__=="__main__": unittest.main()
