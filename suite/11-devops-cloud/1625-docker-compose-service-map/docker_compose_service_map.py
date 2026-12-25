import argparse,json,re,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def analyze(text):
 services={}; current=None; section=False
 for line in text.splitlines():
  if re.match(r'^services\s*:',line): section=True; continue
  if section and re.match(r'^\S',line): section=False
  if not section: continue
  m=re.match(r'^  ([A-Za-z0-9_.-]+):\s*$',line)
  if m: current=m.group(1); services[current]={'depends_on':[],'ports':[]}; continue
  if current:
   m=re.match(r'^\s{4,}depends_on\s*:',line)
   if m: continue
   m=re.match(r'^\s{6,}-\s*([A-Za-z0-9_.-]+)\s*$',line)
   if m and 'ports:' not in line: services[current]['depends_on'].append(m.group(1))
   m=re.match(r'^\s{4,}ports\s*:',line)
   if m: continue
   m=re.match(r'^\s{6,}-\s*"?([0-9]+:[0-9]+(?:/\w+)?)"?\s*$',line)
   if m: services[current]['ports'].append(m.group(1))
 return {'services':services,'service_count':len(services),'parser_note':'Conservative subset parser; anchors, aliases, and complex YAML require a full YAML parser.'}
def main():
 ap=argparse.ArgumentParser(description='Summarize basic Compose service dependencies and port mappings.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('compose_file'); a=ap.parse_args()
 try:r=analyze(Path(a.compose_file).read_text())
 except OSError as e: print(e,file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 0
if __name__=='__main__':sys.exit(main())
