import pathlib, tempfile, unittest
from cron_schedule_auditor import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','cron_schedule_auditor','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_cron(self):
        self.assertEqual(tool.check('*/5 * * * *'),[])
        self.assertTrue(tool.check('99 * * * *'))

if __name__ == "__main__": unittest.main()
