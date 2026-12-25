import pathlib, tempfile, unittest
from nginx_access_log_analyzer import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','nginx_access_log_analyzer','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_log(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'access.log'; p.write_text('127.0.0.1 - - [date] "GET /x HTTP/1.1" 200 12\n')
            d=tool.analyze(p); self.assertEqual(d['parsed'],1); self.assertEqual(d['status']['200'],1)

if __name__ == "__main__": unittest.main()
