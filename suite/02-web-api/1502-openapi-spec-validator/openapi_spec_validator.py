"""Structural validator for JSON-encoded OpenAPI documents."""
import argparse, json
from pathlib import Path
METHODS={"get","put","post","delete","options","head","patch","trace"}

def validate(document):
    errors=[]
    if not isinstance(document,dict): return ["document must be a JSON object"]
    version=document.get("openapi")
    if not isinstance(version,str) or not version.startswith(("3.0.","3.1.")):
        errors.append("openapi must be a supported 3.0.x or 3.1.x version")
    info=document.get("info")
    if not isinstance(info,dict) or not info.get("title") or not info.get("version"):
        errors.append("info.title and info.version are required")
    paths=document.get("paths")
    if not isinstance(paths,dict) or not paths: errors.append("paths must be a non-empty object")
    else:
        ids=set()
        for path,item in paths.items():
            if not isinstance(path,str) or not path.startswith("/"): errors.append(f"invalid path key: {path!r}")
            if not isinstance(item,dict): errors.append(f"{path}: path item must be an object"); continue
            for method,op in item.items():
                if method.lower() not in METHODS: continue
                loc=f"{method.upper()} {path}"
                if not isinstance(op,dict): errors.append(f"{loc}: operation must be an object"); continue
                oid=op.get("operationId")
                if oid:
                    if oid in ids: errors.append(f"{loc}: duplicate operationId {oid}")
                    ids.add(oid)
                if not isinstance(op.get("responses"),dict) or not op["responses"]:
                    errors.append(f"{loc}: at least one response is required")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
    try: doc=json.loads(Path(a.file).read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as e: p.error(str(e))
    errors=validate(doc)
    print("\\n".join(errors) if errors else "OpenAPI structural checks passed")
    raise SystemExit(1 if errors else 0)
if __name__=="__main__": main()
