import argparse,json
from pathlib import Path
def plan(old,new):
    if not isinstance(old,dict) or not isinstance(new,dict): raise ValueError("schemas must be objects")
    out=[]
    for table in sorted(set(old)-set(new)): out.append({"action":"review_drop_table","table":table,"risk":"high"})
    for table in sorted(set(new)-set(old)): out.append({"action":"create_table","table":table,"columns":new[table]})
    for table in sorted(set(old)&set(new)):
        a,b=old[table],new[table]
        if not isinstance(a,dict) or not isinstance(b,dict): raise ValueError(f"{table}: table definition must be object")
        for col in sorted(set(a)-set(b)): out.append({"action":"review_drop_column","table":table,"column":col,"risk":"high"})
        for col in sorted(set(b)-set(a)): out.append({"action":"add_column","table":table,"column":col,"definition":b[col]})
        for col in sorted(set(a)&set(b)):
            if a[col]!=b[col]: out.append({"action":"review_alter_column","table":table,"column":col,"from":a[col],"to":b[col],"risk":"review"})
    return out
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("old"); p.add_argument("new"); a=p.parse_args()
 try: print(json.dumps(plan(json.loads(Path(a.old).read_text()),json.loads(Path(a.new).read_text())),indent=2))
 except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
