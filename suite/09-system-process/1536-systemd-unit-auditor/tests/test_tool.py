import pathlib, tempfile, unittest
from systemd_unit_auditor import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','systemd_unit_auditor','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_unit(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'x.service'; p.write_text('[Unit]\nDescription=x\n')
            self.assertTrue(any('Missing [Service]' in x for x in tool.audit(p)))

if __name__ == "__main__": unittest.main()
