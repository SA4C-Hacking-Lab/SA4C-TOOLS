import argparse, pathlib, re, json
from dataclasses import asdict, dataclass
FOOTER = 'Examples:\npython -m gitignore_auditor .gitignore\npython -m gitignore_auditor .gitignore --json\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
@dataclass
class Finding:
    line: int; pattern: str; level: str; message: str
COMMON = {'.env':'Environment file may contain secrets', '*.pem':'Private-key/certificate material may be committed', '*.key':'Private-key material may be committed', '__pycache__/':'Python cache is not excluded', '.venv/':'Virtual environment is not excluded', 'node_modules/':'Node dependencies are not excluded'}
def audit(path):
    lines=pathlib.Path(path).read_text(encoding='utf-8',errors='replace').splitlines(); seen={}; out=[]
    active=[]
    for n, raw in enumerate(lines,1):
        s=raw.strip()
        if not s or s.startswith('#'): continue
        if s.startswith('!'): active.append((n,s)); continue
        if s in seen: out.append(Finding(n,s,'warning',f'Duplicate of line {seen[s]}'))
        else: seen[s]=n
        if s in COMMON: out.append(Finding(n,s,'info',COMMON[s]))
        if s.endswith('/') and '**' not in s and s.count('/')>2: out.append(Finding(n,s,'info','Deep path rule: confirm it is intended'))
    for pat,msg in COMMON.items():
        if not any(x.strip()==pat for x in lines): out.append(Finding(0,pat,'suggestion',msg))
    for n,s in active: out.append(Finding(n,s,'info','Negation rule re-includes a previously ignored path; check ordering'))
    return out
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Audit .gitignore rules without changing files.'); p.add_argument('file',nargs='?',default='.gitignore'); p.add_argument('--json',action='store_true'); p.add_argument('--fail-on-warning',action='store_true'); p.add_argument('--version',action='version',version='gitignore-auditor 0.1.0'); a=p.parse_args(); f=audit(a.file)
    if a.json: print(json.dumps([asdict(x) for x in f],indent=2,ensure_ascii=False))
    else:
        print(f'Gitignore audit: {a.file}'); print(f'Findings: {len(f)}')
        for x in f: print(f'[{x.level.upper()}] line {x.line}: {x.pattern} — {x.message}')
        if not f: print('No findings.')
    return 1 if a.fail_on_warning and any(x.level=='warning' for x in f) else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
