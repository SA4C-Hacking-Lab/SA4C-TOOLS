import argparse, pathlib, re, sys
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def audit(files, template):
    declared=set(re.findall(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=',template,re.M)); used=set()
    for f in files: used.update(re.findall(r'\b[A-Z][A-Z0-9_]{2,}\b',pathlib.Path(f).read_text(errors='replace')))
    return sorted(used-declared), sorted(declared-used)
def main():
    p=argparse.ArgumentParser(description='Compare uppercase env references with a template.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--template',required=True); p.add_argument('files',nargs='+'); a=p.parse_args()
    missing,unused=audit(a.files,pathlib.Path(a.template).read_text()); print('ENVIRONMENT VARIABLE AUDIT')
    print('Undeclared references:',', '.join(missing) or 'none'); print('Unused declarations:',', '.join(unused) or 'none'); print(FOOTER); return 1 if missing else 0
if __name__=='__main__': sys.exit(main())
