import pathlib, tempfile, unittest
from docker_context_auditor import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','docker_context_auditor','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_docker_context(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t); (p/'.env').write_text('SECRET=x'); (p/'.dockerignore').write_text('.env\n')
            self.assertEqual(tool.audit(p),[])

if __name__ == "__main__": unittest.main()
