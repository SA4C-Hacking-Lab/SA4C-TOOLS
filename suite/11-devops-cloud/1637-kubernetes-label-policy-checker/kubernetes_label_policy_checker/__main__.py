
import argparse, json, re
from pathlib import Path
def audit(text, required=("app.kubernetes.io/name",)):
    docs=[x for x in re.split(r"(?m)^---\s*$",text) if x.strip()]
    results=[]
    for i,doc in enumerate(docs,1):
        labels={}
        in_labels=False
        for line in doc.splitlines():
            if re.match(r"^\s*labels:\s*$",line): in_labels=True; continue
            if in_labels:
                m=re.match(r"^\s{6,}([^:#]+):\s*(.*?)\s*$",line)
                if m: labels[m.group(1).strip()]=m.group(2).strip().strip("'\"")
                elif line.strip() and not line.startswith("      "): in_labels=False
        results.append({"document":i,"labels":labels,"missing_required":[k for k in required if k not in labels]})
    return results
def main():
    p=argparse.ArgumentParser(description="Conservative required-label check for Kubernetes YAML text.")
    p.add_argument("file"); p.add_argument("--required",action="append",default=["app.kubernetes.io/name"]); a=p.parse_args()
    try: rows=audit(Path(a.file).read_text(encoding="utf-8"),a.required)
    except Exception as e: p.error(str(e))
    print(json.dumps(rows,indent=2))
if __name__=="__main__": main()
