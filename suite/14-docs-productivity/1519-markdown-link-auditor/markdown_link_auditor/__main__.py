import argparse,json,re
from pathlib import Path
LINK=re.compile(r"!??\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
def audit(text):
    links=LINK.findall(text); seen=set(); duplicates=[]
    for u in links:
        if u in seen and u not in duplicates: duplicates.append(u)
        seen.add(u)
    return {"link_count":len(links),"links":links,"duplicate_destinations":duplicates,
            "empty_destination_count":text.count("]()")}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: print(json.dumps(audit(Path(a.file).read_text()),indent=2))
 except OSError as e: p.error(str(e))
if __name__=="__main__": main()
