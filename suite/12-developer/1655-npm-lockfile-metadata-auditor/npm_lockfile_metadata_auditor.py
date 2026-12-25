import argparse,json,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def audit(d):
    issues=[]
    if not isinstance(d,dict): return ["Root must be a JSON object."]
    if not isinstance(d.get("lockfileVersion"),int): issues.append("Missing or invalid lockfileVersion.")
    if not isinstance(d.get("packages",{}),dict): issues.append("Missing packages object.")
    if not isinstance(d.get("dependencies",{}),dict): issues.append("Missing dependencies object (legacy field).")
    return issues
def main():
    p=SA4CArgumentParser(description="Audit package-lock.json structure.")
    p.add_argument("file"); a=p.parse_args()
    try: d=json.loads(Path(a.file).read_text(encoding="utf-8")); issues=audit(d)
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    for x in issues: print("[WARN] "+x)
    if not issues: print("[OK] Basic lockfile metadata looks consistent.")
    return 1 if issues else 0
if __name__=="__main__": raise SystemExit(main())
