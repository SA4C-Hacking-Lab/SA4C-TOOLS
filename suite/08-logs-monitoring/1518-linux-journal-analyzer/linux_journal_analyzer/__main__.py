import argparse,json,re
from pathlib import Path
LEVELS=("emerg","alert","crit","err","warning","notice","info","debug")
def analyze(text):
    counts={x:0 for x in LEVELS}; services={}
    for line in text.splitlines():
        low=line.lower()
        for level in LEVELS:
            if re.search(r"\b"+level+r"\b",low): counts[level]+=1; break
        m=re.search(r"\b([\w.-]+)\[(\d+)\]:",line)
        if m: services[m.group(1)]=services.get(m.group(1),0)+1
    return {"lines":len(text.splitlines()),"severity_counts":counts,"services":services}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: print(json.dumps(analyze(Path(a.file).read_text(errors="replace")),indent=2))
 except OSError as e: p.error(str(e))
if __name__=="__main__": main()
