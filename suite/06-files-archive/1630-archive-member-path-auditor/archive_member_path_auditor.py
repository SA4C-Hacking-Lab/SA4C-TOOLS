import argparse,json,sys,zipfile
from pathlib import PurePosixPath
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def audit(path):
 out=[]; seen=set()
 with zipfile.ZipFile(path) as z:
  for info in z.infolist():
   name=info.filename; parts=PurePosixPath(name).parts; issues=[]
   if name.startswith(('/','\\')) or (len(name)>1 and name[1]==':'): issues.append('absolute path')
   if '..' in parts: issues.append('parent traversal segment')
   if name in seen: issues.append('duplicate member name')
   seen.add(name)
   if issues: out.append({'member':name,'issues':issues})
 return {'member_count':len(z.infolist()),'findings':out,'finding_count':len(out)}
def main():
 ap=argparse.ArgumentParser(description='Read ZIP central directory only; never extracts archive members.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('archive'); a=ap.parse_args()
 try:r=audit(a.archive)
 except (OSError,zipfile.BadZipFile) as e: print(str(e),file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 1 if r['finding_count'] else 0
if __name__=='__main__':sys.exit(main())
