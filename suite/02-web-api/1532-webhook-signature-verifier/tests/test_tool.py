import pathlib, tempfile, unittest
from webhook_signature_verifier import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','webhook_signature_verifier','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_signature(self):
        import hmac,hashlib
        payload=b'hello'; sig=hmac.new(b'secret',payload,hashlib.sha256).hexdigest()
        self.assertTrue(tool.verify(payload,'secret',sig)); self.assertFalse(tool.verify(payload,'wrong',sig))

if __name__ == "__main__": unittest.main()
