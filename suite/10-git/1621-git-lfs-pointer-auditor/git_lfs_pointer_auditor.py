import argparse,json,re,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
PTR=re.compile(rb'version https://git-lfs.github.com/spec/v1\noid sha256:[0-9a-f]{64}\nsize [0-9]+\n?\Z')
def inspect(path):
 p=Path(path); data=p.read_bytes(); looks=data.startswith(b'version https://git-lfs.github.com/spec/v1')
 if not looks: return None
 valid=bool(PTR.fullmatch(data)); result={'path':str(p),'valid':valid}
 if valid:
  lines=data.decode('ascii').splitlines(); result.update(oid=lines[1].split(':',1)[1],size=int(lines[2].split()[1]))
 else: result['issue']='Malformed Git LFS pointer structure'
 return result
def main():
 ap=argparse.ArgumentParser(description='Read-only Git LFS pointer auditor.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('paths',nargs='+'); a=ap.parse_args(); out=[]
 for x in a.paths:
  p=Path(x)
  if p.is_file():
   r=inspect(p)
   if r: out.append(r)
  elif p.is_dir():
   for f in p.rglob('*'):
    if f.is_file():
     try:
      r=inspect(f)
      if r: out.append(r)
     except OSError: pass
  else: print(f'not found: {x}',file=sys.stderr); return 2
 print(json.dumps({'pointers':out,'invalid':sum(not x['valid'] for x in out)},indent=2)); return 1 if any(not x['valid'] for x in out) else 0
if __name__=='__main__': sys.exit(main())
