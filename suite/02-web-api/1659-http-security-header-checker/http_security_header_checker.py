import argparse,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
EXPECTED={"strict-transport-security":"HSTS","content-security-policy":"CSP","x-content-type-options":"X-Content-Type-Options","referrer-policy":"Referrer-Policy","permissions-policy":"Permissions-Policy"}
def parse(text):
    h={}
    for line in text.splitlines():
        if ":" in line:
            k,v=line.split(":",1); h[k.strip().lower()]=v.strip()
    return h
def audit(h):
    return [(label,key in h,h.get(key,"")) for key,label in EXPECTED.items()]
def main():
    p=SA4CArgumentParser(description="Check a saved HTTP header text dump; no network requests.")
    p.add_argument("file"); a=p.parse_args()
    try: h=parse(Path(a.file).read_text(encoding="utf-8"))
    except OSError as e: print(e,file=sys.stderr); return 2
    results=audit(h)
    for label,ok,val in results: print(f"[{'OK' if ok else 'MISSING'}] {label}"+(f": {val}" if val else ""))
    return 1 if any(not x[1] for x in results) else 0
if __name__=="__main__": raise SystemExit(main())
