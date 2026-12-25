import argparse,json
from pathlib import Path
try: import tomllib
except ImportError: import tomli as tomllib
def audit(d):
    project=d.get("project",{}); lic=project.get("license")
    return {"project_name":project.get("name"),"license":lic,
            "license_declared":bool(lic),"classifiers":[x for x in project.get("classifiers",[]) if "License ::" in x],
            "note":"Metadata presence check only; does not determine legal license compatibility."}
def main():
    p=argparse.ArgumentParser(description="Inspect project.license and license classifiers in pyproject.toml.")
    p.add_argument("file",nargs="?",default="pyproject.toml"); a=p.parse_args()
    try:
        with open(a.file,"rb") as f: print(json.dumps(audit(tomllib.load(f)),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
