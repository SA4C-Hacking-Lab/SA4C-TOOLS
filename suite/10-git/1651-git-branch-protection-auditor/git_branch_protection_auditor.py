import argparse,json,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def audit(d):
    findings=[]
    if not d.get("required_pull_request_reviews"): findings.append("Missing required pull-request reviews.")
    checks=d.get("required_status_checks")
    if not checks: findings.append("No required status checks configured.")
    if d.get("allow_force_pushes",{}).get("enabled",False): findings.append("Force pushes are enabled.")
    if d.get("allow_deletions",{}).get("enabled",False): findings.append("Branch deletion is enabled.")
    if d.get("enforce_admins",{}).get("enabled") is False: findings.append("Administrators are exempt from protection.")
    return findings
def main():
    p=SA4CArgumentParser(description="Audit an exported branch-protection JSON document.")
    p.add_argument("file",help="Path to exported JSON"); p.add_argument("--strict",action="store_true",help="Return exit 1 when findings exist")
    a=p.parse_args()
    try: data=json.loads(Path(a.file).read_text(encoding="utf-8"))
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    if not isinstance(data,dict): print("ERROR: expected a JSON object",file=sys.stderr); return 2
    findings=audit(data)
    print("BRANCH PROTECTION AUDIT")
    if findings:
        for x in findings: print(f"[WARN] {x}")
    else: print("[OK] No configured gaps detected.")
    return 1 if a.strict and findings else 0
if __name__=="__main__": raise SystemExit(main())
