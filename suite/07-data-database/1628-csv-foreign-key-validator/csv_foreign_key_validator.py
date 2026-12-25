import argparse,csv,json,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def read(path):
 with open(path,newline='',encoding='utf-8-sig') as f:
  r=csv.DictReader(f)
  if not r.fieldnames: raise ValueError('CSV header is missing')
  return list(r)
def validate(parent_rows,parent_key,child_rows,child_key):
 if not parent_rows and not parent_key: raise ValueError('Parent key required')
 if parent_rows and parent_key not in parent_rows[0]: raise ValueError('Parent key column not found')
 if child_rows and child_key not in child_rows[0]: raise ValueError('Child key column not found')
 keys={r.get(parent_key,'') for r in parent_rows}; missing=[{'row':i,'value':r.get(child_key,'')} for i,r in enumerate(child_rows,2) if r.get(child_key,'') not in keys]
 return {'parent_keys':len(keys),'child_rows':len(child_rows),'orphan_count':len(missing),'orphans':missing}
def main():
 ap=argparse.ArgumentParser(description='Check CSV child foreign keys against a parent CSV.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('parent'); ap.add_argument('child'); ap.add_argument('--parent-key',required=True); ap.add_argument('--child-key',required=True); a=ap.parse_args()
 try:r=validate(read(a.parent),a.parent_key,read(a.child),a.child_key)
 except (OSError,ValueError) as e: print(str(e),file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 1 if r['orphan_count'] else 0
if __name__=='__main__':sys.exit(main())
