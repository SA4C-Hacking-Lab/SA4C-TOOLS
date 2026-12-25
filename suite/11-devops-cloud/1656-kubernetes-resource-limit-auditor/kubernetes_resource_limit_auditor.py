import argparse,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
try:
 import yaml
except ImportError: yaml=None
def audit(doc):
    issues=[]
    if not isinstance(doc,dict): return issues
    spec=doc.get("spec",{}); pod=spec.get("template",{}).get("spec",spec)
    for c in pod.get("containers",[]) if isinstance(pod,dict) else []:
        name=c.get("name","<unnamed>"); res=c.get("resources",{})
        if not res.get("requests"): issues.append(f"{name}: resource requests missing")
        if not res.get("limits"): issues.append(f"{name}: resource limits missing")
    return issues
def main():
    p=SA4CArgumentParser(description="Check Kubernetes YAML resource requests/limits.")
    p.add_argument("file"); a=p.parse_args()
    if yaml is None: print("Install PyYAML: pip install pyyaml",file=sys.stderr); return 2
    try: docs=list(yaml.safe_load_all(Path(a.file).read_text(encoding="utf-8")))
    except Exception as e: print(f"YAML error: {e}",file=sys.stderr); return 2
    issues=[x for d in docs for x in audit(d)]
    for x in issues: print("[WARN] "+x)
    if not issues: print("[OK] No missing container resources found in recognized pod specs.")
    return 1 if issues else 0
if __name__=="__main__": raise SystemExit(main())
