import unittest
from log_timestamp_auditor import audit
class T(unittest.TestCase):
 def test_iso(self): self.assertEqual(audit(['2026-12-24T10:20:30Z'])['iso8601'],1)
if __name__ == "__main__": unittest.main()
