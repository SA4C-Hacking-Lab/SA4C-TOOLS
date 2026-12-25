
import argparse, json
from pathlib import Path
def select(lines, field, value):
    for n,line in enumerate(lines,1):
        if not line.strip(): continue
        obj=json.loads(line)
        if isinstance(obj,dict) and str(obj.get(field))==value: yield obj
def main():
    p=argparse.ArgumentParser(description="Select JSONL objects by exact top-level field equality.")
    p.add_argument("file"); p.add_argument("--field",required=True); p.add_argument("--equals",required=True); a=p.parse_args()
    try:
        for obj in select(Path(a.file).read_text(encoding="utf-8").splitlines(),a.field,a.equals): print(json.dumps(obj,ensure_ascii=False))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
