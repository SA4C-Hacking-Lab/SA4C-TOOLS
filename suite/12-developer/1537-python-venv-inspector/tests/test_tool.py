import pathlib, tempfile, unittest
from python_venv_inspector import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','python_venv_inspector','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_venv(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t); (p/'pyvenv.cfg').write_text('home = /usr/bin\n')
            d=tool.inspect(p); self.assertTrue(d['config_exists']); self.assertTrue(d['likely_broken'])

if __name__ == "__main__": unittest.main()
