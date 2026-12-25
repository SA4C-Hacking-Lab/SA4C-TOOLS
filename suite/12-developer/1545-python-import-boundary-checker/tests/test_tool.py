import subprocess,sys,unittest

class CliTests(unittest.TestCase):
 def test_help_and_attribution(self):
  p=subprocess.run([sys.executable,"-m","python_import_boundary_checker","--help"],capture_output=True,text=True)
  self.assertEqual(p.returncode,0,p.stderr)
  self.assertIn("This package 📦 was created by  Liton Islam.",p.stdout)
  self.assertIn("👑👑👑👑SA4C👑👑👑👑👑",p.stdout)
  self.assertIn("🔥 Satanism Anhilation 🔥",p.stdout)

if __name__=="__main__": unittest.main()
