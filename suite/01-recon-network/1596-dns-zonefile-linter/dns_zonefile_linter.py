import argparse,json,sys
TYPES={"A","AAAA","CNAME","MX","NS","TXT","SRV","PTR","CAA","SOA"}
def lint(path):
 out=[]
 for n,line in enumerate(open(path,encoding="utf8"),1):
  s=line.split(";",1)[0].strip()
  if not s or s.startswith("$"): continue
  p=s.split(); positions=[i for i,x in enumerate(p) if x.upper() in TYPES]
  if not positions: out.append({"line":n,"severity":"warning","message":"unknown record type"})
  elif positions[0]+1>=len(p): out.append({"line":n,"severity":"error","message":"missing RDATA"})
 return out
def main():
 p=argparse.ArgumentParser(description="Basic DNS zone file structure linter."); p.add_argument("file"); a=p.parse_args(); r=lint(a.file); print(json.dumps(r,indent=2)); return int(any(x["severity"]=="error" for x in r))
if __name__=="__main__": sys.exit(main())
