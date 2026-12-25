import argparse,json,re,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def inspect(text):
 services=[]; current=None; profiles={}
 for line in text.splitlines():
  m=re.match(r'^  ([A-Za-z0-9_.-]+):\s*$',line)
  if m and current is None: current=m.group(1); services.append(current); profiles[current]=[]; continue
  if current and re.match(r'^  [^ ]',line): current=None
  if current:
   pm=re.match(r'^\s{4,}profiles:\s*\[(.*?)\]',line)
   if pm: profiles[current]=[x.strip().strip("'\"") for x in pm.group(1).split(',') if x.strip()]
 return {'services':services,'profiles':profiles,'parser_note':'Lightweight indentation inspection; use Docker Compose for full YAML validation.'}
def main():
 p=argparse.ArgumentParser(description='Inventory Compose service profiles (heuristic, not a YAML parser).',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); a=p.parse_args()
 try: print(json.dumps(inspect(open(a.file,encoding='utf-8').read()),indent=2)); return 0
 except (OSError,UnicodeError) as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
