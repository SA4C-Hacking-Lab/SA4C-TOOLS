import argparse, json, subprocess
def inspect(path="."):
    p=subprocess.run(["git","for-each-ref","--format=%(refname:short)|%(objectname)|%(objecttype)|%(subject)","refs/tags"],cwd=path,text=True,capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.strip() or "git tag inspection failed")
    rows=[]
    for line in p.stdout.splitlines():
        parts=line.split("|",3)
        if len(parts)==4: rows.append(dict(zip(("name","object","type","subject"),parts)))
    return rows
def main():
    p=argparse.ArgumentParser(description="Inventory local Git tags and their target metadata.")
    p.add_argument("path",nargs="?",default="."); p.add_argument("--json",action="store_true"); a=p.parse_args()
    try: rows=inspect(a.path)
    except Exception as e: p.error(str(e))
    print(json.dumps(rows,indent=2) if a.json else "\n".join(f"{x['name']} {x['object'][:12]}" for x in rows))
if __name__=="__main__": main()
