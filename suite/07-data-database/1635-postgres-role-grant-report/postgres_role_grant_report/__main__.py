
import argparse, json, re
from pathlib import Path
ROLE=re.compile(r"\bCREATE\s+ROLE\s+([A-Za-z_][\w$]*)",re.I)
GRANT=re.compile(r"\bGRANT\s+(.+?)\s+TO\s+([A-Za-z_][\w$]*)",re.I)
def report(sql):
    return {"roles":sorted(set(ROLE.findall(sql))),"grants":[{"privileges":m.group(1).strip(),"grantee":m.group(2)} for m in GRANT.finditer(sql)]}
def main():
    p=argparse.ArgumentParser(description="Extract role and GRANT statements from SQL text; no database connection.")
    p.add_argument("file"); a=p.parse_args()
    try: data=report(Path(a.file).read_text(encoding="utf-8"))
    except Exception as e: p.error(str(e))
    print(json.dumps(data,indent=2))
if __name__=="__main__": main()
