import pathlib, tempfile, unittest
from sql_migration_order_checker import __main__ as tool

class ToolTests(unittest.TestCase):
    def test_help(self):
        import subprocess,sys
        r=subprocess.run([sys.executable,'-m','sql_migration_order_checker','--help'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('This package 📦 was created by  Liton Islam.',r.stdout)
        self.assertTrue(r.stdout.rstrip().endswith('🔥 Satanism Anhilation 🔥'))
    def test_migrations(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t); (p/'V1_init.sql').write_text(''); (p/'V3_next.sql').write_text('')
            d=tool.inspect(p); self.assertEqual(d['gaps'],[2])

if __name__ == "__main__": unittest.main()
