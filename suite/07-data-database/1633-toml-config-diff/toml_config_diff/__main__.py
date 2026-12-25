
import argparse, json
try: import tomllib
except ImportError: import tomli as tomllib
def flatten(d,prefix=""):
    out={}
    for k,v in d.items():
        key=f"{prefix}.{k}" if prefix else k
        if isinstance(v,dict): out.update(flatten(v,key))
        else: out[key]=v
    return out
def compare(a,b):
    x,y=flatten(a),flatten(b)
    return {"added":{k:y[k] for k in y.keys()-x.keys()},"removed":{k:x[k] for k in x.keys()-y.keys()},"changed":{k:{"before":x[k],"after":y[k]} for k in x.keys()&y.keys() if x[k]!=y[k]}}
def main():
    p=argparse.ArgumentParser(description="Compare TOML configuration keys and values.")
    p.add_argument("before"); p.add_argument("after"); a=p.parse_args()
    try:
        with open(a.before,"rb") as f: x=tomllib.load(f)
        with open(a.after,"rb") as f: y=tomllib.load(f)
    except Exception as e: p.error(str(e))
    print(json.dumps(compare(x,y),indent=2,default=str))
if __name__=="__main__": main()
