import pathlib, tempfile, unittest
from jsonl_integrity_checker import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','jsonl_integrity_checker','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_jsonl(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t)/'a.jsonl'; p.write_text('{"a":1}\nnope\n')
            n,e,d=tool.inspect(p); self.assertEqual(n,1); self.assertEqual(len(e),1); self.assertEqual(len(d),64)

if __name__ == "__main__": unittest.main()
