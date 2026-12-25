
import argparse, hashlib, json
from pathlib import Path
def manifest(root):
    root=Path(root); rows=[]
    for f in sorted(x for x in root.rglob("*") if x.is_file()):
        h=hashlib.sha256()
        with f.open("rb") as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
        rows.append({"path":str(f.relative_to(root)),"size":f.stat().st_size,"sha256":h.hexdigest()})
    return rows
def main():
    p=argparse.ArgumentParser(description="Create a SHA-256 inventory of release artifacts.")
    p.add_argument("directory"); p.add_argument("--output",default="SHA256-MANIFEST.json"); a=p.parse_args()
    try: rows=manifest(a.directory); Path(a.output).write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
    except Exception as e: p.error(str(e))
    print(f"Manifest written: {a.output} ({len(rows)} files)")
if __name__=="__main__": main()
