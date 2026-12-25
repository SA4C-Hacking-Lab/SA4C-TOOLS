import argparse,json,re
from pathlib import Path
PATTERNS={"pyproject.toml":re.compile(r'(?m)^\s*version\s*=\s*["\']([^"\']+)'),
          "package.json":re.compile(r'"version"\s*:\s*"([^"]+)"'),
          "Cargo.toml":re.compile(r'(?m)^\s*version\s*=\s*["\']([^"\']+)')}
def inspect(root):
    rows=[]
    for name,pat in PATTERNS.items():
        f=Path(root)/name
        if f.exists():
            m=pat.search(f.read_text(encoding="utf-8"))
            rows.append({"file":name,"version":m.group(1) if m else None})
    versions={x["version"] for x in rows if x["version"]}
    return {"declarations":rows,"consistent":len(versions)<=1,"distinct_versions":sorted(versions)}
def main():
    p=argparse.ArgumentParser(description="Compare simple version declarations in common project metadata files.")
    p.add_argument("directory",nargs="?",default="."); a=p.parse_args()
    try: print(json.dumps(inspect(a.directory),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
