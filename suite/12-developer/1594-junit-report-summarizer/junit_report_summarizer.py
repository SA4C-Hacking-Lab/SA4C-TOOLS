import argparse,json,sys,xml.etree.ElementTree as ET
def summarize(path):
 root=ET.parse(path).getroot(); suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite")); out={k:0 for k in ("tests","failures","errors","skipped")}
 for s in suites:
  for k in out: out[k]+=int(s.attrib.get(k,0) or 0)
 out["passed_estimate"]=max(0,out["tests"]-out["failures"]-out["errors"]-out["skipped"]); return out
def main():
 p=argparse.ArgumentParser(description="Summarize JUnit XML test reports."); p.add_argument("report"); a=p.parse_args(); r=summarize(a.report); print(json.dumps(r,indent=2)); return int(bool(r["failures"] or r["errors"]))
if __name__=="__main__": sys.exit(main())
