import argparse,json,re
from pathlib import Path
URL=re.compile(r"^https?://[^\s/$.?#].[^\s]*$",re.I)
def validate(urls):
    return [{"url":u,"syntax_valid":bool(URL.match(u))} for u in urls if u.strip()]
def main():
    p=argparse.ArgumentParser(description="Validate URL syntax from a list; does not make network requests.")
    p.add_argument("file"); p.add_argument("--cache"); a=p.parse_args()
    try:
        rows=validate(Path(a.file).read_text().splitlines())
        if a.cache: Path(a.cache).write_text(json.dumps(rows,indent=2)+"\n")
    except Exception as e: p.error(str(e))
    print(json.dumps(rows,indent=2))
if __name__=="__main__": main()
