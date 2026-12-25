
import argparse, json, re
from pathlib import Path
REF=re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?:(?::-|-\??|:\??)[^}]*)?\}")
def audit(text, declared=()):
    refs=set(REF.findall(text)); declared=set(declared)
    return {"referenced":sorted(refs),"unresolved":sorted(refs-declared)}
def main():
    p=argparse.ArgumentParser(description="Find Compose variable references absent from a supplied environment allowlist.")
    p.add_argument("file"); p.add_argument("--allow",action="append",default=[]); a=p.parse_args()
    try: result=audit(Path(a.file).read_text(encoding="utf-8"),a.allow)
    except Exception as e: p.error(str(e))
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
