import argparse,json,sys,xml.etree.ElementTree as ET
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def outcomes(xml_text):
 root=ET.fromstring(xml_text); out={}
 for case in root.iter('testcase'):
  key='::'.join(x for x in (case.get('classname',''),case.get('name','')) if x)
  status='failed' if case.find('failure') is not None or case.find('error') is not None else ('skipped' if case.find('skipped') is not None else 'passed')
  out[key]=status
 return out
def detect(reports):
 seen={}
 for label,content in reports.items():
  for name,status in outcomes(content).items(): seen.setdefault(name,[]).append({'report':label,'status':status})
 return [{'test':k,'runs':v} for k,v in sorted(seen.items()) if len({x['status'] for x in v})>1]
def main():
 p=argparse.ArgumentParser(description='Compare JUnit XML reports for inconsistent outcomes.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('reports',nargs='+'); a=p.parse_args()
 try: r=detect({f:open(f,encoding='utf-8').read() for f in a.reports})
 except (OSError,UnicodeError,ET.ParseError) as e: print(e,file=sys.stderr); return 2
 print(json.dumps({'flaky_candidates':r},indent=2)); return 0
if __name__=='__main__': sys.exit(main())
