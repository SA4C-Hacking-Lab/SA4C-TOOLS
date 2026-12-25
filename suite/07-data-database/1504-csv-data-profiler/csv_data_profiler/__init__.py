"""Profile a CSV file without changing its contents."""
import argparse, csv, json, math
from collections import Counter
from pathlib import Path

def profile(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames: raise ValueError("CSV must include a header row")
        rows=list(reader)
    out={"rows":len(rows),"columns":{}}
    for name in reader.fieldnames:
        vals=[(r.get(name) or "").strip() for r in rows]
        present=[v for v in vals if v!=""]
        col={"missing":len(vals)-len(present),"distinct":len(set(present))}
        nums=[]
        for v in present:
            try:
                n=float(v)
                if math.isfinite(n): nums.append(n)
                else: nums=[]; break
            except ValueError: nums=[]; break
        if present and len(nums)==len(present):
            col["numeric"]={"min":min(nums),"max":max(nums),"mean":sum(nums)/len(nums)}
        else:
            col["top_values"]=Counter(present).most_common(5)
        out["columns"][name]=col
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
    try: print(json.dumps(profile(a.file),indent=2))
    except (OSError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
