import argparse,re,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
FORBIDDEN=re.compile(r"\b(insert|update|delete|merge|drop|alter|create|truncate|grant|revoke|call|copy|vacuum|refresh|do)\b",re.I)
def check(sql):
    s=re.sub(r"/\*.*?\*/"," ",sql,flags=re.S); s=re.sub(r"--[^\n]*"," ",s).strip()
    if not re.match(r"^(select|with)\b",s,re.I): return False,"Only SELECT or WITH statements are accepted."
    if FORBIDDEN.search(s): return False,"Potentially mutating/administrative keyword found."
    if ";" in s.rstrip(";"): return False,"Multiple statements are not accepted."
    return True,"Read-only syntax heuristic passed; not a database security boundary."
def main():
    p=SA4CArgumentParser(description="Conservative SQL text preflight; does not connect to a database.")
    p.add_argument("file"); a=p.parse_args()
    try: ok,msg=check(Path(a.file).read_text(encoding="utf-8"))
    except OSError as e: print(e,file=sys.stderr); return 2
    print(("[PASS] " if ok else "[BLOCK] ")+msg); return 0 if ok else 1
if __name__=="__main__": raise SystemExit(main())
