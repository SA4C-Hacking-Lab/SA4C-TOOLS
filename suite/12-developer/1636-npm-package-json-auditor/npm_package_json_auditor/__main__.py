
import argparse, json
from pathlib import Path
def audit(d):
    issues=[]
    for k in ("name","version"):
        if not isinstance(d.get(k),str) or not d[k].strip(): issues.append(f"missing-or-invalid:{k}")
    if "private" not in d: issues.append("private-field-not-explicit")
    if not isinstance(d.get("scripts",{}),dict): issues.append("scripts-must-be-object")
    for group in ("dependencies","devDependencies","peerDependencies","optionalDependencies"):
        if group in d and not isinstance(d[group],dict): issues.append(f"{group}-must-be-object")
    return {"name":d.get("name"),"version":d.get("version"),"issues":issues,"dependency_counts":{g:len(d.get(g,{})) for g in ("dependencies","devDependencies","peerDependencies","optionalDependencies") if isinstance(d.get(g,{}),dict)}}
def main():
    p=argparse.ArgumentParser(description="Audit package.json metadata and dependency sections.")
    p.add_argument("file",nargs="?",default="package.json"); a=p.parse_args()
    try: d=json.loads(Path(a.file).read_text(encoding="utf-8"))
    except Exception as e: p.error(str(e))
    print(json.dumps(audit(d),indent=2))
if __name__=="__main__": main()
