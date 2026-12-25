import argparse,json
from pathlib import Path
def validate_file(path,required=()):
    errors=[]; count=0
    with Path(path).open(encoding="utf-8") as f:
        for n,line in enumerate(f,1):
            if not line.strip(): continue
            count+=1
            try: obj=json.loads(line)
            except json.JSONDecodeError as e: errors.append({"line":n,"error":e.msg}); continue
            if not isinstance(obj,dict): errors.append({"line":n,"error":"record must be a JSON object"}); continue
            for key in required:
                if key not in obj: errors.append({"line":n,"error":f"missing required key: {key}"})
    return {"records":count,"errors":errors}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); p.add_argument("--required",action="append",default=[]); a=p.parse_args()
 try: r=validate_file(a.file,a.required)
 except OSError as e: p.error(str(e))
 print(json.dumps(r,indent=2)); raise SystemExit(bool(r["errors"]))
if __name__=="__main__": main()
