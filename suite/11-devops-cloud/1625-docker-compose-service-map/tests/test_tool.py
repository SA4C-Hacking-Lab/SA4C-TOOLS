import unittest
from docker_compose_service_map import analyze
class Tests(unittest.TestCase):
 def test_services(self):
  r=analyze('services:\n  web:\n    depends_on:\n      - db\n    ports:\n      - "8080:80"\n  db:\n    image: postgres'); self.assertEqual(r['service_count'],2); self.assertEqual(r['services']['web']['ports'],['8080:80'])
if __name__=='__main__':unittest.main()
