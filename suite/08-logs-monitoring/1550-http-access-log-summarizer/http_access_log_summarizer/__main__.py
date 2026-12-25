import argparse,json,re,collections
from pathlib import Path
PAT=re.compile(r'^(\S+) \S+ \S+ \[[^]]+\] "([A-Z]+) ([^ ]+) [^"]+" (\d{3}) (\S+)')
def main():
 p=argparse.ArgumentParser(description='Summarize common/combined-style HTTP access logs.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('logfile');p.add_argument('--top',type=int,default=10,help='top paths to show');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args();status=collections.Counter();paths=collections.Counter();clients=collections.Counter();bad=0;total=0
 for line in Path(a.logfile).read_text(encoding='utf-8',errors='replace').splitlines():
  m=PAT.match(line)
  if not m: bad+=1;continue
  ip,method,path,code,_=m.groups();total+=1;status[code]+=1;paths[path]+=1;clients[ip]+=1
 r={'parsed_requests':total,'unparsed_lines':bad,'status_codes':dict(sorted(status.items())),'top_paths':paths.most_common(a.top),'top_clients':clients.most_common(a.top)}
 print(json.dumps(r,indent=2) if a.json else f"Parsed requests: {total}\nUnparsed lines: {bad}\nStatus codes: {dict(status)}\nTop paths: {paths.most_common(a.top)}")
 return 0
if __name__=='__main__': raise SystemExit(main())
