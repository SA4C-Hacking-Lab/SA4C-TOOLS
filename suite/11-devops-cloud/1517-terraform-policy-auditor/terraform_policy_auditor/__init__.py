import argparse,json
from pathlib import Path
def audit(plan):
    if not isinstance(plan,dict) or not isinstance(plan.get("resource_changes",[]),list): raise ValueError("expected Terraform plan JSON with resource_changes[]")
    findings=[]
    for rc in plan.get("resource_changes",[]):
        addr=rc.get("address","unknown"); change=rc.get("change",{}); actions=change.get("actions",[])
        after=change.get("after") or {}
        if "delete" in actions: findings.append({"address":addr,"rule":"resource-deletion","severity":"high"})
        if "ingress" in after and isinstance(after["ingress"],list):
            for rule in after["ingress"]:
                cidrs=rule.get("cidr_blocks",[]) if isinstance(rule,dict) else []
                if "0.0.0.0/0" in cidrs or "::/0" in cidrs:
                    findings.append({"address":addr,"rule":"public-ingress","severity":"high"})
        if any(word in addr.lower() for word in ("bucket","storage","disk")) and after.get("encrypted") is False:
            findings.append({"address":addr,"rule":"unencrypted-storage","severity":"high"})
    return findings
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: r=audit(json.loads(Path(a.file).read_text()))
 except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
 print(json.dumps(r,indent=2)); raise SystemExit(bool(r))
if __name__=="__main__": main()
