import pathlib, tempfile, unittest
from gitignore_auditor import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','gitignore_auditor','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'.gitignore'; p.write_text('.env\n.env\n')
            self.assertTrue(any(x.level=='warning' for x in tool.audit(p)))

if __name__ == "__main__": unittest.main()
