import argparse,json,re,sys
from pathlib import Path

def audit(text):
 findings=[]; lines=text.splitlines(); in_containers=False; current=None; seen=set()
 for n,line in enumerate(lines,1):
  m=re.match(r'\\s*-?\\s*name:\\s*([\\w.-]+)\\s*$',line)
  if m and any('containers:' in x for x in lines[max(0,n-5):n-1]): current=m.group(1); seen=set()
  if re.match(r'\\s*(requests|limits):\\s*$',line):
   kind=line.strip(': ').strip()
   for resource in ('cpu','memory'):
    if not any(re.match(r'\\s+'+resource+r':\\s*\\S+',x) for x in lines[n:n+4]): findings.append({'line':n,'container':current,'severity':'MEDIUM','message':f'{kind} missing {resource} entry near this block'})
 return findings

def main(argv=None):
 p=argparse.ArgumentParser(description='Audit Kubernetes workload resource requests and limits.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('input'); a=p.parse_args(argv)
 try: print(json.dumps(audit(Path(a.input).read_text()),indent=2)); return 0
 except OSError as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())