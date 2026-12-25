import unittest
from http_method_matrix import matrix
class Test(unittest.TestCase):
 def test_uppercase(self): self.assertEqual(matrix([{"path":"/a","methods":["get"]}])[0]["methods"],["GET"])
if __name__=="__main__": unittest.main()
