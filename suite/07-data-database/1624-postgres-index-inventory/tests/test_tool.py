import unittest
from postgres_index_inventory import inventory
class Tests(unittest.TestCase):
 def test_basic(self):
  x=inventory('CREATE UNIQUE INDEX IF NOT EXISTS ix_users ON public.users USING btree (email);'); self.assertEqual(len(x),1); self.assertTrue(x[0]['unique']); self.assertEqual(x[0]['table'],'public.users')
if __name__=='__main__':unittest.main()
