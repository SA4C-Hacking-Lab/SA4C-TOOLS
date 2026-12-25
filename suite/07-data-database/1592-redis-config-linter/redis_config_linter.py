import argparse,json,sys
def lint(path):
 out=[]
 for n,line in enumerate(open(path,encoding="utf8"),1):
  s=line.strip()
  if not s or s.startswith("#"): continue
  p=s.split(None,1); k=p[0].lower(); v=p[1].lower() if len(p)>1 else ""
  if k=="bind" and "0.0.0.0" in v: out.append({"line":n,"severity":"high","message":"bind exposes all IPv4 interfaces"})
  if k=="protected-mode" and v=="no": out.append({"line":n,"severity":"high","message":"protected mode disabled"})
  if k=="requirepass" and not v: out.append({"line":n,"severity":"error","message":"missing password value"})
 return out
def main():
 p=argparse.ArgumentParser(description="Lint Redis config exposure defaults."); p.add_argument("file"); a=p.parse_args(); r=lint(a.file); print(json.dumps(r,indent=2)); return int(bool(r))
if __name__=="__main__": sys.exit(main())
