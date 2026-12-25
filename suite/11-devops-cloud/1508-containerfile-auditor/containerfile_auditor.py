"""Read-only static security checks for Dockerfiles and Containerfiles."""
import argparse,json,re
from pathlib import Path
def audit(text):
    findings=[]
    for n,line in enumerate(text.splitlines(),1):
        s=line.strip()
        if not s or s.startswith("#"): continue
        upper=s.upper()
        if upper.startswith("FROM ") and re.search(r":latest(?:\s|$)",s,re.I):
            findings.append({"line":n,"rule":"unpinned-base-image","severity":"medium","message":"Avoid floating latest tags; pin a reviewed version or digest."})
        if upper.startswith("USER ROOT") or upper=="USER 0":
            findings.append({"line":n,"rule":"root-user","severity":"high","message":"Container explicitly selects root; prefer a dedicated non-root user."})
        if upper.startswith("ADD ") and "http" in s.lower():
            findings.append({"line":n,"rule":"remote-add","severity":"medium","message":"Review remote ADD; fetch and verify artifacts explicitly."})
        if re.search(r"(PASSWORD|TOKEN|SECRET|API_KEY)\s*=",s,re.I) and upper.startswith(("ENV ","ARG ")):
            findings.append({"line":n,"rule":"possible-secret-build-arg","severity":"high","message":"Potential secret in build metadata; use a secret-management mechanism."})
        if upper.startswith("EXPOSE ") and any(x in s for x in ("22","2375","2376")):
            findings.append({"line":n,"rule":"sensitive-port-exposed","severity":"medium","message":"Review exposure of administrative/container-daemon ports."})
    return findings
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
    try: findings=audit(Path(a.file).read_text())
    except OSError as e: p.error(str(e))
    print(json.dumps(findings,indent=2)); raise SystemExit(1 if findings else 0)
if __name__=="__main__": main()
