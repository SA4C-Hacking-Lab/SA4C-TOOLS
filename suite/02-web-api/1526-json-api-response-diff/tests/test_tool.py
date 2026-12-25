import unittest
from json_api_response_diff import compare
class T(unittest.TestCase):
 def test_shape_diff(self):
  r=compare({'id':1,'old':True,'token':'a'},{'id':'1','new':2,'token':'b'})
  self.assertEqual(r['added'],['new']);self.assertEqual(r['removed'],['old']);self.assertEqual(r['type_changed'],['id'])
if __name__=='__main__':unittest.main()
