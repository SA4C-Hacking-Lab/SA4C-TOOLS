import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description='Build a read-only file-size inventory for a directory.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('root',nargs='?',default='.');p.add_argument('--top',type=int,default=20,help='number of largest files to show');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args()
 if a.top<0: p.error('--top must be non-negative')
 root=Path(a.root);items=[];errors=0
 for f in root.rglob('*'):
  try:
   if f.is_file(): items.append({'path':str(f.relative_to(root)),'bytes':f.stat().st_size})
  except OSError: errors+=1
 items.sort(key=lambda x:(-x['bytes'],x['path']));total=sum(x['bytes'] for x in items);r={'files':len(items),'total_bytes':total,'largest':items[:a.top],'stat_errors':errors}
 print(json.dumps(r,indent=2) if a.json else f"Files: {len(items)}\nTotal: {total:,} bytes\nStat errors: {errors}\n"+'\n'.join(f"{x['bytes']:>12,}  {x['path']}" for x in r['largest']))
 return 0
if __name__=='__main__': raise SystemExit(main())
