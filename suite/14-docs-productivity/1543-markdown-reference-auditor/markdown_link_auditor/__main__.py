import argparse,json,re
from pathlib import Path
LINK=re.compile(r'!?\[[^\]]*\]\(([^)]+)\)')
def main():
 p=argparse.ArgumentParser(description='Audit relative Markdown links and image targets.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('root',nargs='?',default='.');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args();root=Path(a.root).resolve();issues=[]
 for md in sorted(root.rglob('*.md')):
  try: content=md.read_text(encoding='utf-8')
  except (OSError,UnicodeError): continue
  for n,line in enumerate(content.splitlines(),1):
   for m in LINK.finditer(line):
    target=m.group(2).strip().split()[0].strip('<>')
    if not target or target.startswith(('#','http://','https://','mailto:','data:')): continue
    path=(md.parent/target.split('#',1)[0]).resolve()
    if not path.exists(): issues.append({'file':str(md.relative_to(root)),'line':n,'target':target})
 r={'files_scanned':sum(1 for _ in root.rglob('*.md')),'broken_links':issues,'ok':not issues}
 print(json.dumps(r,indent=2) if a.json else f"Markdown files: {r['files_scanned']}\nBroken local links: {len(issues)}\n"+'\n'.join(f"{x['file']}:{x['line']} -> {x['target']}" for x in issues))
 return bool(issues)
if __name__=='__main__': raise SystemExit(main())
