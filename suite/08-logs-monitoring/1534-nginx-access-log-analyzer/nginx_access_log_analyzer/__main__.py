import argparse, collections, re, pathlib, json
FOOTER = 'Examples:\npython -m nginx_access_log_analyzer access.log --top 5\npython -m nginx_access_log_analyzer access.log --json\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
PAT=re.compile(r'^(\S+) \S+ \S+ \[[^]]+\] "(\S+) ([^ ]+)(?: [^"]*)?" (\d{3}) (\S+)')
def analyze(path,limit=1000000):
    stats={'lines':0,'parsed':0,'malformed':0,'status':{},'methods':{},'paths':{}}
    with open(path,encoding='utf-8',errors='replace') as f:
        for i,line in enumerate(f,1):
            if i>limit: break
            stats['lines']+=1; m=PAT.match(line)
            if not m: stats['malformed']+=1; continue
            _ip,method,target,status,_bytes=m.groups(); stats['parsed']+=1
            for bucket,key in [('status',status),('methods',method),('paths',target)]: stats[bucket][key]=stats[bucket].get(key,0)+1
    for k in ('status','methods','paths'): stats[k]=dict(sorted(stats[k].items(),key=lambda x:(-x[1],x[0])))
    return stats
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Analyze Nginx access logs (common/combined request format).'); p.add_argument('file'); p.add_argument('--top',type=int,default=10); p.add_argument('--max-lines',type=int,default=1000000); p.add_argument('--json',action='store_true'); p.add_argument('--version',action='version',version='nginx-access-log-analyzer 0.1.0'); a=p.parse_args(); d=analyze(a.file,max(0,a.max_lines))
    if a.json: print(json.dumps(d,indent=2))
    else:
        print(f"Lines {d['lines']} | Parsed {d['parsed']} | Malformed {d['malformed']}")
        for k in ('status','methods','paths'):
            print(f'\nTop {k}:')
            for key,val in list(d[k].items())[:max(0,a.top)]: print(f'  {key}: {val}')
    return 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
