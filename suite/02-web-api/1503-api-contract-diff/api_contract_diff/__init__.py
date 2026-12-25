"""Compare two JSON OpenAPI path maps for breaking removals."""
import argparse, json
from pathlib import Path
METHODS={"get","put","post","delete","options","head","patch","trace"}

def compare(old,new):
    if not isinstance(old,dict) or not isinstance(new,dict): raise ValueError("both documents must be JSON objects")
    op=old.get("paths",{}); np=new.get("paths",{})
    if not isinstance(op,dict) or not isinstance(np,dict): raise ValueError("paths must be objects")
    changes=[]
    for path, item in op.items():
        if path not in np: changes.append({"type":"removed_path","path":path,"breaking":True}); continue
        if isinstance(item,dict) and isinstance(np[path],dict):
            for method in item:
                if method.lower() in METHODS and method not in np[path]:
                    changes.append({"type":"removed_method","path":path,"method":method.upper(),"breaking":True})
    return changes

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("old"); p.add_argument("new"); a=p.parse_args()
    try:
        old=json.loads(Path(a.old).read_text()); new=json.loads(Path(a.new).read_text())
        changes=compare(old,new)
    except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
    print(json.dumps(changes,indent=2)); raise SystemExit(1 if changes else 0)
if __name__=="__main__": main()
