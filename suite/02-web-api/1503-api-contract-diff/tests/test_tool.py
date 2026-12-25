import unittest
from api_contract_diff import compare
class DiffTests(unittest.TestCase):
    def test_removed_path_and_method(self):
        old={"paths":{"/a":{"get":{},"post":{}},"/b":{"get":{}}}}
        new={"paths":{"/a":{"get":{}}}}
        c=compare(old,new)
        self.assertEqual(len(c),2)
        self.assertTrue(all(x["breaking"] for x in c))
    def test_addition_is_not_breaking(self):
        self.assertEqual(compare({"paths":{}},{"paths":{"/new":{"get":{}}}}),[])
    def test_bad_paths(self):
        with self.assertRaises(ValueError): compare({"paths":[]},{"paths":{}})
if __name__=="__main__": unittest.main()
