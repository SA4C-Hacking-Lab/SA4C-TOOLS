
import argparse, json, subprocess
def inspect(path="."):
    p = subprocess.run(["git","worktree","list","--porcelain"], cwd=path, text=True, capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.strip() or "git worktree list failed")
    rows=[]; item={}
    for line in p.stdout.splitlines():
        if not line:
            if item: rows.append(item); item={}
        elif " " in line:
            k,v=line.split(" ",1); item[k]=v
        else: item[line]=""
    if item: rows.append(item)
    return rows
def main():
    ap=argparse.ArgumentParser(description="Inventory Git worktrees.")
    ap.add_argument("path",nargs="?",default="."); ap.add_argument("--json",action="store_true")
    a=ap.parse_args()
    try: rows=inspect(a.path)
    except Exception as e: ap.error(str(e))
    print(json.dumps(rows,indent=2) if a.json else "\n".join(f"{r.get('worktree')} [{r.get('branch','detached')}]" for r in rows))
if __name__=="__main__": main()
