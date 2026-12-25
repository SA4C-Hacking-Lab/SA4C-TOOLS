import argparse, json, re, sys
from pathlib import Path

def keys(path):
    found=[]; duplicates=[]
    for no,line in enumerate(Path(path).read_text(encoding='utf-8').splitlines(),1):
        s=line.strip()
        if not s or s.startswith('#'): continue
        m=re.match(r'(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=',s)
        if m:
            k=m.group(1)
            if k in found: duplicates.append({'key':k,'line':no})
            found.append(k)
    return set(found),duplicates

def main():
 p=argparse.ArgumentParser(description='Compare dotenv keys; values are never displayed.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('source');p.add_argument('template');p.add_argument('--json',action='store_true',help='emit machine-readable report')
 a=p.parse_args(); sk,sd=keys(a.source); tk,td=keys(a.template)
 r={'missing_from_source':sorted(tk-sk),'extra_in_source':sorted(sk-tk),'source_duplicates':sd,'template_duplicates':td,'ok':not(sd or td or tk-sk)}
 print(json.dumps(r,indent=2) if a.json else '\n'.join([f"Missing: {', '.join(r['missing_from_source']) or 'none'}",f"Extra: {', '.join(r['extra_in_source']) or 'none'}",f"Duplicate declarations: {len(sd)+len(td)}",'Result: '+('PASS' if r['ok'] else 'REVIEW')]))
 return 0 if r['ok'] else 1
if __name__=='__main__': raise SystemExit(main())
