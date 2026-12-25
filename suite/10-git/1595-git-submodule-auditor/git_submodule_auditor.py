import argparse,configparser,json,sys
def audit(path):
 c=configparser.ConfigParser(); c.read(path,encoding="utf8"); out=[]; seen=set()
 for s in c.sections():
  p=c.get(s,"path",fallback="").strip(); u=c.get(s,"url",fallback="").strip()
  if not p or not u: out.append({"section":s,"error":"missing path or URL"})
  if p in seen: out.append({"section":s,"error":"duplicate path: "+p})
  seen.add(p)
 return out
def main():
 p=argparse.ArgumentParser(description="Audit static Git submodule metadata."); p.add_argument("file",nargs="?",default=".gitmodules"); a=p.parse_args(); r=audit(a.file); print(json.dumps(r,indent=2)); return int(bool(r))
if __name__=="__main__": sys.exit(main())
