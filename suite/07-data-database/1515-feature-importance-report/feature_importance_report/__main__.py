import argparse,json,math
from pathlib import Path
def summarize(scores):
    if not isinstance(scores,dict) or not scores: raise ValueError("scores must be a non-empty object")
    vals={}
    for k,v in scores.items():
        if not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0: raise ValueError(f"invalid score for {k}")
        vals[k]=float(v)
    total=sum(vals.values())
    if total<=0: raise ValueError("at least one score must be positive")
    return [{"feature":k,"score":v,"share":v/total} for k,v in sorted(vals.items(),key=lambda x:(-x[1],x[0]))]
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: print(json.dumps(summarize(json.loads(Path(a.file).read_text())),indent=2))
 except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
