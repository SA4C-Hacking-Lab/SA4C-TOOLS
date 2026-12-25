import argparse,csv,json,sys
from collections import Counter
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def profile(path,limit=5):
    with open(path,newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f); counts=Counter(); samples={k:[] for k in (r.fieldnames or [])}; distinct={k:set() for k in (r.fieldnames or [])}; rows=0
        for row in r:
            rows+=1
            for k,v in row.items():
                v="" if v is None else v
                if not v.strip(): counts[k]+=1
                elif len(samples[k])<limit and v not in samples[k]: samples[k].append(v)
                if len(distinct[k])<100000: distinct[k].add(v)
    return {"rows":rows,"columns":{k:{"missing":counts[k],"distinct_lower_bound":len(distinct[k]),"samples":samples[k]} for k in (r.fieldnames or [])}}
def main():
    p=SA4CArgumentParser(description="Profile a CSV file without changing it.")
    p.add_argument("file"); p.add_argument("--samples",type=int,default=5); p.add_argument("--json",action="store_true"); a=p.parse_args()
    if a.samples<0: p.error("--samples must be >= 0")
    try: result=profile(a.file,a.samples)
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    if a.json: print(json.dumps(result,indent=2,ensure_ascii=False))
    else:
        print(f"CSV PROFILE — {result['rows']} rows")
        for k,v in result["columns"].items(): print(f"{k}: missing={v['missing']} distinct≤100k={v['distinct_lower_bound']} samples={v['samples']}")
    return 0
if __name__=="__main__": raise SystemExit(main())
