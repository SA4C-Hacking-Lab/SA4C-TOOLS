import argparse, pathlib, fnmatch, json
FOOTER = 'Examples:\npython -m docker_context_auditor .\npython -m docker_context_auditor . --json\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
SENSITIVE=('.env','.npmrc','.pypirc','id_rsa','id_ed25519','*.pem','*.key','*.p12','*.pfx','credentials*','secrets*')
BULKY=('node_modules','vendor','.git','.venv','venv','__pycache__','dist','build')
def ignored(rel,patterns):
    state=False
    for pat in patterns:
        pat=pat.strip()
        if not pat or pat.startswith('#'): continue
        neg=pat.startswith('!'); pat=pat[1:] if neg else pat
        if fnmatch.fnmatch(rel,pat) or (pat.endswith('/') and (rel==pat[:-1] or rel.startswith(pat))): state=not neg
    return state
def audit(root):
    base=pathlib.Path(root); ig=base/'.dockerignore'; patterns=ig.read_text(errors='replace').splitlines() if ig.is_file() else []; findings=[]
    for p in base.rglob('*'):
        if not p.is_file(): continue
        rel=p.relative_to(base).as_posix()
        if ignored(rel,patterns): continue
        name=p.name.lower()
        if any(fnmatch.fnmatch(name,x.lower()) for x in SENSITIVE): findings.append({'level':'high','path':rel,'message':'Potential secret or credential file is included in build context'})
        if any(part in BULKY for part in p.parts): findings.append({'level':'medium','path':rel,'message':'Potentially bulky directory is included in build context'})
    return findings
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Audit Docker build context exposure using .dockerignore patterns.'); p.add_argument('directory',nargs='?',default='.'); p.add_argument('--json',action='store_true'); p.add_argument('--version',action='version',version='docker-context-auditor 0.1.0'); a=p.parse_args(); rows=audit(a.directory)
    if a.json: print(json.dumps(rows,indent=2))
    else:
        print(f'Docker context findings: {len(rows)}')
        for x in rows: print(f"[{x['level'].upper()}] {x['path']}: {x['message']}")
        if not rows: print('No likely exposure found; review Dockerfile COPY/ADD instructions separately.')
    return 1 if any(x['level']=='high' for x in rows) else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
