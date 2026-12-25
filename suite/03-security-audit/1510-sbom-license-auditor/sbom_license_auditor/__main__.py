"""Read-only license and duplicate-component checks for JSON SBOMs."""
import argparse,json
from pathlib import Path
REVIEW_LICENSES={"GPL-3.0-only","AGPL-3.0-only","SSPL-1.0","BUSL-1.1"}
def audit(doc):
    if not isinstance(doc,dict): raise ValueError("SBOM root must be an object")
    if isinstance(doc.get("components"),list): components=doc["components"]
    elif isinstance(doc.get("packages"),list): components=doc["packages"]
    else: raise ValueError("expected CycloneDX components[] or SPDX packages[]")
    seen=set(); findings=[]
    for c in components:
        if not isinstance(c,dict): continue
        name=c.get("name") or c.get("SPDXID") or "unnamed"
        version=c.get("version") or "unknown"
        key=(name.lower(),version)
        if key in seen: findings.append({"rule":"duplicate-component","component":name,"version":version})
        seen.add(key)
        licenses=[]
        for lic in c.get("licenses",[]):
            if isinstance(lic,dict):
                obj=lic.get("license",lic); licenses.append(obj.get("id") or obj.get("name") or "")
        if c.get("licenseConcluded"): licenses.append(c["licenseConcluded"])
        if c.get("licenseDeclared"): licenses.append(c["licenseDeclared"])
        licenses=[x for x in licenses if x]
        if not licenses: findings.append({"rule":"missing-license","component":name,"version":version})
        for lic in licenses:
            if lic in REVIEW_LICENSES: findings.append({"rule":"license-review-required","component":name,"license":lic})
    return {"components":len(components),"findings":findings}
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
    try: result=audit(json.loads(Path(a.file).read_text()))
    except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
    print(json.dumps(result,indent=2)); raise SystemExit(1 if result["findings"] else 0)
if __name__=="__main__": main()
