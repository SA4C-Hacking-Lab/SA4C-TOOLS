"""Audit a tabular ML dataset before model training."""
import argparse,csv,json
from collections import Counter
from pathlib import Path
def audit(path,target=None):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f); rows=list(reader); fields=reader.fieldnames or []
    if not fields: raise ValueError("dataset needs a header")
    if not rows: raise ValueError("dataset needs at least one data row")
    report={"rows":len(rows),"columns":len(fields),"duplicate_rows":len(rows)-len({tuple(r.get(k) for k in fields) for r in rows}),"features":{}}
    for k in fields:
        vals=[(r.get(k) or "").strip() for r in rows]
        report["features"][k]={"missing":sum(v=="" for v in vals),"distinct":len(set(vals)),
                               "high_cardinality":len(set(vals))/len(rows)>.95}
    if target:
        if target not in fields: raise ValueError(f"target column not found: {target}")
        counts=Counter((r.get(target) or "").strip() for r in rows)
        report["target"]={"column":target,"class_counts":dict(counts),
                          "minority_share":min(counts.values())/len(rows) if counts else 0}
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); p.add_argument("--target"); a=p.parse_args()
    try: print(json.dumps(audit(a.file,a.target),indent=2))
    except (OSError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
