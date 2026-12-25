import argparse,json,collections
from pathlib import Path
def profile(lines):
    types=collections.defaultdict(collections.Counter); total=0
    for n,line in enumerate(lines,1):
        if not line.strip(): continue
        obj=json.loads(line)
        if not isinstance(obj,dict): raise ValueError(f"line {n}: expected JSON object")
        total+=1
        for k,v in obj.items(): types[k][type(v).__name__]+=1
    return {"record_count":total,"fields":{k:dict(v) for k,v in sorted(types.items())}}
def main():
    p=argparse.ArgumentParser(description="Profile field presence and observed value types in JSONL objects.")
    p.add_argument("file"); a=p.parse_args()
    try: print(json.dumps(profile(Path(a.file).read_text().splitlines()),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
