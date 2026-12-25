import argparse,pathlib,re,sys
from collections import Counter
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
PATTERNS={'iso8601':re.compile(r'\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}'),'syslog':re.compile(r'\b[A-Z][a-z]{2} +\d{1,2} \d{2}:\d{2}:\d{2}'),'epoch_ms':re.compile(r'\b1\d{12}\b'),'epoch_s':re.compile(r'\b1\d{9}\b')}
def audit(lines):
    counts=Counter()
    for line in lines:
        found=[k for k,p in PATTERNS.items() if p.search(line)]
        counts[found[0] if found else 'unrecognized']+=1
    return counts
def main():
    p=argparse.ArgumentParser(description='Summarize timestamp styles in logs.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); a=p.parse_args(); c=audit(pathlib.Path(a.file).read_text(errors='replace').splitlines())
    print('LOG TIMESTAMP AUDIT'); [print(f'{k}: {v}') for k,v in sorted(c.items())]; print(FOOTER); return 0
if __name__=='__main__': sys.exit(main())
