import argparse,json,re,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def cells(line):
 s=line.strip().strip('|'); return [x.strip() for x in s.split('|')]
def validate(text):
 lines=text.splitlines(); issues=[]
 for i,line in enumerate(lines):
  if '|' not in line: continue
  if i+1<len(lines) and re.fullmatch(r'\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*',lines[i+1]):
   head=len(cells(line))
   for j in range(i+2,len(lines)):
    if '|' not in lines[j]: break
    if len(cells(lines[j]))!=head: issues.append({'line':j+1,'expected':head,'actual':len(cells(lines[j]))})
 return {'valid':not issues,'issues':issues}
def main():
 p=argparse.ArgumentParser(description='Check Markdown pipe tables.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
 try: r=validate(open(a.file,encoding='utf-8').read())
 except (OSError,UnicodeError) as e: print(e,file=sys.stderr); return 2
 print(json.dumps(r,indent=2) if a.json else ('PASS' if r['valid'] else 'FAIL')+'\n'+'\n'.join(str(x) for x in r['issues'])); return 0 if r['valid'] else 1
if __name__=='__main__': sys.exit(main())
