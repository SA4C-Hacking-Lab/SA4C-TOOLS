import argparse,configparser,json,sys
def inspect(path):
 p=configparser.ConfigParser(strict=True,interpolation=None)
 try: p.read(path,encoding="utf-8"); return {"valid":True,"sections":p.sections(),"errors":[]}
 except (configparser.Error,OSError,UnicodeError) as e: return {"valid":False,"sections":[],"errors":[str(e)]}
def main():
 a=argparse.ArgumentParser(description="Audit INI syntax and duplicate options."); a.add_argument("file"); a.add_argument("--json",action="store_true"); x=a.parse_args(); r=inspect(x.file); print(json.dumps(r,indent=2) if x.json else r); return 0 if r["valid"] else 1
if __name__=="__main__": sys.exit(main())
