"""Compare two CSV snapshots for simple distribution drift."""
import argparse,csv,json,math
from pathlib import Path
def load(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))
def drift(reference,current,threshold=0.2):
    if not 0 <= threshold <= 1: raise ValueError("threshold must be between 0 and 1")
    if not reference or not current: raise ValueError("both datasets need at least one row")
    keys=set(reference[0]) & set(current[0]); report={}
    for k in sorted(keys):
        a=[r.get(k,"") for r in reference if r.get(k,"") not in ("",None)]
        b=[r.get(k,"") for r in current if r.get(k,"") not in ("",None)]
        if not a or not b: report[k]={"status":"insufficient_data"}; continue
        try:
            x=[float(v) for v in a]; y=[float(v) for v in b]
            if not all(math.isfinite(v) for v in x+y): raise ValueError()
            base=abs(sum(x)/len(x)); delta=abs(sum(y)/len(y)-sum(x)/len(x))/max(base,1e-12)
            report[k]={"kind":"numeric","relative_mean_shift":delta,"drift":delta>threshold}
        except ValueError:
            ca={v:a.count(v)/len(a) for v in set(a)}; cb={v:b.count(v)/len(b) for v in set(b)}
            distance=sum(abs(ca.get(v,0)-cb.get(v,0)) for v in set(ca)|set(cb))/2
            report[k]={"kind":"categorical","distribution_distance":distance,"drift":distance>threshold}
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("reference"); p.add_argument("current"); p.add_argument("--threshold",type=float,default=.2); a=p.parse_args()
    try: print(json.dumps(drift(load(a.reference),load(a.current),a.threshold),indent=2))
    except (OSError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
