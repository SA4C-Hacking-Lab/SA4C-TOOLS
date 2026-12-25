import argparse,json,re,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def parse(text):
 out={}
 for no,line in enumerate(text.splitlines(),1):
  s=line.strip()
  if not s or s.startswith(('#','-')): continue
  m=re.match(r'^([A-Za-z0-9_.-]+)\s*==\s*([^;\s]+)',s)
  if m: out[m.group(1).lower().replace('_','-')]=m.group(2)
 return out
def compare(old,new):
 a,b=parse(old),parse(new)
 return {'added':{k:b[k] for k in sorted(b.keys()-a.keys())},'removed':{k:a[k] for k in sorted(a.keys()-b.keys())},'changed':{k:{'from':a[k],'to':b[k]} for k in sorted(a.keys()&b.keys()) if a[k]!=b[k]},'unversioned_or_unparsed_new':len(new.splitlines())-len(b)}
def main():
 ap=argparse.ArgumentParser(description='Compare pinned requirements files; ignores unpinned and option lines.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('old'); ap.add_argument('new'); a=ap.parse_args()
 try:r=compare(Path(a.old).read_text(),Path(a.new).read_text())
 except OSError as e: print(e,file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 0
if __name__=='__main__':sys.exit(main())
