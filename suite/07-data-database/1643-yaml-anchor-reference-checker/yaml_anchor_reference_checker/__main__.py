import argparse,json,re
from pathlib import Path
ANCHOR=re.compile(r'(?<![\w])&([A-Za-z0-9_-]+)')
ALIAS=re.compile(r'(?<![\w])\*([A-Za-z0-9_-]+)')
def check(text):
    anchors=ANCHOR.findall(text); aliases=ALIAS.findall(text)
    return {"anchors":sorted(set(anchors)),"undefined_aliases":sorted(set(aliases)-set(anchors)),
            "duplicate_anchor_names":sorted(x for x in set(anchors) if anchors.count(x)>1),
            "note":"Text-level check only; not a complete YAML parser."}
def main():
    p=argparse.ArgumentParser(description="Check YAML anchor and alias names with a conservative text scan.")
    p.add_argument("file"); a=p.parse_args()
    try: print(json.dumps(check(Path(a.file).read_text(encoding="utf-8")),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
