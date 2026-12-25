import pathlib, tempfile, unittest
from backup_manifest_verifier import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','backup_manifest_verifier','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_manifest(self):
        import hashlib
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t); (p/'x').write_bytes(b'abc'); m=p/'manifest.txt'; m.write_text(hashlib.sha256(b'abc').hexdigest()+'  x\n')
            self.assertEqual(tool.verify(p,m)[0]['status'],'ok')

if __name__ == "__main__": unittest.main()
