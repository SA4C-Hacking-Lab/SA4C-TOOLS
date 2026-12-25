import unittest
from incident_timeline_builder import build
class Tests(unittest.TestCase):
 def test_sorts_and_normalizes(self):
  r=build([{"timestamp":"2026-01-02T00:00:00Z"},{"timestamp":"2026-01-01T00:00:00+00:00"}])
  self.assertTrue(r["events"][0]["timestamp"].startswith("2026-01-01"))
 def test_bad_timestamp_reported(self):
  r=build([{"timestamp":"yesterday"}]); self.assertEqual(len(r["invalid_events"]),1)
 def test_non_list(self):
  with self.assertRaises(ValueError): build({})
if __name__=="__main__": unittest.main()
