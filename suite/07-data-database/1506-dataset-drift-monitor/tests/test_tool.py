import unittest
from dataset_drift_monitor import drift
class DriftTests(unittest.TestCase):
    def test_numeric_shift(self):
        a=[{"x":"1"},{"x":"1"}]; b=[{"x":"3"},{"x":"3"}]
        self.assertTrue(drift(a,b,.2)["x"]["drift"])
    def test_categorical_shift(self):
        a=[{"c":"a"},{"c":"a"}]; b=[{"c":"b"},{"c":"b"}]
        self.assertEqual(drift(a,b)["c"]["distribution_distance"],1)
    def test_threshold_validation(self):
        with self.assertRaises(ValueError): drift([{"x":"1"}],[{"x":"2"}],2)
if __name__=="__main__": unittest.main()
