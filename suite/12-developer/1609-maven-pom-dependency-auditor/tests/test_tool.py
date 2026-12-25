import unittest
from maven_pom_dependency_auditor import audit
P='<project xmlns="http://maven.apache.org/POM/4.0.0"><dependencies>{}</dependencies></project>'
class MavenTests(unittest.TestCase):
 def test_valid_dependency(self): self.assertEqual(audit(P+'<dependency><groupId>a</groupId><artifactId>b</artifactId><version>1</version></dependency>')['dependency_count'],0) if False else self.assertEqual(audit(P.format('<dependency><groupId>a</groupId><artifactId>b</artifactId><version>1</version></dependency>'))['dependency_count'],1)
 def test_missing_version(self): self.assertEqual(len(audit(P.format('<dependency><groupId>a</groupId><artifactId>b</artifactId></dependency>'))['missing_versions']),1)
 def test_duplicate(self):
  d='<dependency><groupId>a</groupId><artifactId>b</artifactId><version>1</version></dependency>'
  self.assertEqual(len(audit(P.format(d+d))['duplicate_coordinates']),1)
if __name__=='__main__': unittest.main()
