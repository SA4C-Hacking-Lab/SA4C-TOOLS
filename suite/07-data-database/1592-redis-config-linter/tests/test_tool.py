import tempfile,unittest
from redis_config_linter import lint
class Test(unittest.TestCase):
 def test_wildcard_bind(self):
  with tempfile.NamedTemporaryFile(mode="w+",encoding="utf8") as f:
   f.write("bind 0.0.0.0"); f.flush(); self.assertEqual(lint(f.name)[0]["severity"],"high")
if __name__=="__main__": unittest.main()
