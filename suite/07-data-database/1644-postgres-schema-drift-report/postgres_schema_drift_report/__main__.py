import argparse,json,re
from pathlib import Path
def normalize(s):
    return re.sub(r"\s+"," ",re.sub(r"--[^\n]*","",s)).strip().rstrip(";").lower()
def compare(a,b):
    x={normalize(s) for s in re.split(r";\s*(?:\n|$)",a) if normalize(s)}
    y={normalize(s) for s in re.split(r";\s*(?:\n|$)",b) if normalize(s)}
    return {"added":sorted(y-x),"removed":sorted(x-y),"unchanged_count":len(x&y),
            "note":"Statement-level text comparison; not semantic SQL schema analysis."}
def main():
    p=argparse.ArgumentParser(description="Compare SQL schema snapshots at normalized statement level.")
    p.add_argument("before"); p.add_argument("after"); a=p.parse_args()
    try: print(json.dumps(compare(Path(a.before).read_text(),Path(a.after).read_text()),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
