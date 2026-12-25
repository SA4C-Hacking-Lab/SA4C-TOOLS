import argparse, pathlib, sys
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def inspect(text):
    s=text.upper(); out=[]
    if 'FROM' not in s: out.append('missing FROM instruction')
    if ':LATEST' in s or 'FROM ' in s and any(x.strip().endswith(':latest') for x in text.splitlines() if x.strip().upper().startswith('FROM ')): out.append('avoid floating latest image tags')
    if 'ADD ' in s: out.append('review ADD; COPY is usually more predictable')
    if 'USER ' not in s: out.append('no USER instruction; consider non-root runtime')
    if 'HEALTHCHECK' not in s: out.append('no HEALTHCHECK instruction (optional)')
    return out
def main():
    p=argparse.ArgumentParser(description='Audit Dockerfile hygiene (static checks only).',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--strict',action='store_true'); a=p.parse_args()
    out=inspect(pathlib.Path(a.file).read_text()); print('DOCKERFILE POLICY REPORT')
    for x in out: print(' - '+x)
    print(f'Findings: {len(out)}'); print(FOOTER); return int(bool(out) and a.strict)
if __name__=='__main__': sys.exit(main())
