import argparse,json,sys,zipfile,posixpath
from pathlib import Path

def audit(path):
 findings=[]
 with zipfile.ZipFile(path) as z:
  for info in z.infolist():
   name=info.filename.replace('\\\\','/')
   norm=posixpath.normpath(name)
   mode=(info.external_attr>>16)&0xffff
   if name.startswith('/') or (len(name)>1 and name[1]==':'): findings.append({'member':info.filename,'severity':'HIGH','issue':'Absolute path'})
   if norm=='..' or norm.startswith('../'): findings.append({'member':info.filename,'severity':'HIGH','issue':'Path traversal'})
   if (mode & 0o170000)==0o120000: findings.append({'member':info.filename,'severity':'MEDIUM','issue':'Symbolic-link entry'})
 return findings
def main(argv=None):
 p=argparse.ArgumentParser(description='Audit ZIP archive member paths without extracting files.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('archive'); a=p.parse_args(argv)
 try: f=audit(a.archive); print(json.dumps({'findings':f,'safe':not any(x['severity']=='HIGH' for x in f)},indent=2)); return 1 if f else 0
 except (OSError,zipfile.BadZipFile) as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())