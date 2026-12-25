import argparse,ast,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description='Check Python imports against an allow-list of top-level modules.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('root',nargs='?',default='.');p.add_argument('--allow',default='',help='comma-separated allowed module names');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args();allowed={x.strip() for x in a.allow.split(',') if x.strip()};issues=[];count=0
 for f in Path(a.root).rglob('*.py'):
  try: tree=ast.parse(f.read_text(encoding='utf-8'))
  except (OSError,SyntaxError,UnicodeError) as e: issues.append({'file':str(f),'error':str(e)});continue
  count+=1
  for n in ast.walk(tree):
   names=[]
   if isinstance(n,ast.Import): names=[x.name.split('.')[0] for x in n.names]
   elif isinstance(n,ast.ImportFrom) and n.module: names=[n.module.split('.')[0]]
   for name in names:
    if allowed and name not in allowed: issues.append({'file':str(f),'line':n.lineno,'module':name})
 r={'files_parsed':count,'allow_list_enabled':bool(allowed),'violations':issues,'ok':not issues}
 print(json.dumps(r,indent=2) if a.json else f"Python files parsed: {count}\nBoundary violations: {len(issues)}\n"+'\n'.join(str(x) for x in issues))
 return bool(issues)
if __name__=='__main__': raise SystemExit(main())
