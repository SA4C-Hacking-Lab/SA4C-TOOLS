import argparse,json,re
from pathlib import Path
DECL=re.compile(r'^\s*variable\s+"([^"]+)"\s*\{',re.M); ASSIGN=re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=',re.M)
def main():
 p=argparse.ArgumentParser(description='Compare Terraform variable declarations and tfvars assignments.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('root',nargs='?',default='.');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args();root=Path(a.root);decl=set();assigned=set()
 for f in root.rglob('*.tf'): decl.update(DECL.findall(f.read_text(encoding='utf-8',errors='replace')))
 for f in list(root.rglob('*.tfvars'))+list(root.rglob('*.tfvars.json')):
  txt=f.read_text(encoding='utf-8',errors='replace')
  assigned.update(ASSIGN.findall(txt) if f.suffix!='.json' else re.findall(r'"([A-Za-z_][A-Za-z0-9_]*)"\s*:',txt))
 r={'declared':sorted(decl),'assigned':sorted(assigned),'assigned_but_undeclared':sorted(assigned-decl),'declared_but_unassigned':sorted(decl-assigned),'ok':not(assigned-decl)}
 print(json.dumps(r,indent=2) if a.json else f"Declared: {len(decl)}\nAssigned: {len(assigned)}\nUndeclared assignments: {', '.join(r['assigned_but_undeclared']) or 'none'}\nUnassigned declarations: {', '.join(r['declared_but_unassigned']) or 'none'}")
 return bool(assigned-decl)
if __name__=='__main__': raise SystemExit(main())
