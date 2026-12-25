import argparse,json,re
from pathlib import Path
IMAGE=re.compile(r'^\s*image:\s*["\']?([^"\'\s#]+)',re.M)
def audit(text):
    rows=[]
    for image in IMAGE.findall(text):
        tag=image.rsplit(":",1)[-1] if ":" in image.rsplit("/",1)[-1] else "latest"
        rows.append({"image":image,"tag":tag,"mutable_or_unpinned":tag=="latest"})
    return {"images":rows,"review_count":sum(x["mutable_or_unpinned"] for x in rows),
            "note":"Conservative YAML text scan; digest pinning and YAML semantics require full parser validation."}
def main():
    p=argparse.ArgumentParser(description="Find Kubernetes image references and flag latest or unpinned tags.")
    p.add_argument("file"); a=p.parse_args()
    try: print(json.dumps(audit(Path(a.file).read_text()),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
