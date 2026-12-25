import argparse,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def summarize(path):
 root=ET.parse(path).getroot(); suites=[root] if root.tag=='testsuite' else list(root.iter('testsuite'))
 return {s.get('name','unnamed'):{'tests':int(s.get('tests','0')),'failures':int(s.get('failures','0')),'errors':int(s.get('errors','0')),'time':float(s.get('time','0'))} for s in suites}
def compare(old,new):
 a,b=summarize(old),summarize(new); out={}
 for k in sorted(a.keys()|b.keys()):
  x,y=a.get(k),b.get(k); out[k]={'status':'added' if x is None else 'removed' if y is None else 'changed','before':x,'after':y,'duration_delta':None if x is None or y is None else round(y['time']-x['time'],6)}
 return out
def main():
 ap=argparse.ArgumentParser(description='Compare two JUnit XML reports by suite name.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('baseline'); ap.add_argument('current'); a=ap.parse_args()
 try:r=compare(a.baseline,a.current)
 except (OSError,ET.ParseError) as e: print(str(e),file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 0
if __name__=='__main__':sys.exit(main())
