import argparse,json
from pathlib import Path
def inspect(d):
    scripts=d.get("scripts",{})
    if not isinstance(scripts,dict): raise ValueError("scripts must be an object")
    review=[]
    markers=("curl ","wget ","bash -c","sh -c","eval ","sudo ")
    for name,cmd in scripts.items():
        if not isinstance(cmd,str): review.append({"name":name,"issue":"script value is not a string"}); continue
        hits=[m.strip() for m in markers if m in cmd]
        if hits: review.append({"name":name,"command":cmd,"review_markers":hits})
    return {"scripts":scripts,"count":len(scripts),"manual_review":review}
def main():
    p=argparse.ArgumentParser(description="Inventory package.json scripts and flag command patterns for manual review.")
    p.add_argument("file",nargs="?",default="package.json"); a=p.parse_args()
    try: print(json.dumps(inspect(json.loads(Path(a.file).read_text())),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
