import argparse,json,re,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def validate(text):
 lines=text.splitlines(); issues=[]
 if not lines or lines[0].strip()!='---': return {'has_frontmatter':False,'issues':['Missing opening --- front matter delimiter']}
 try: end=next(i for i in range(1,len(lines)) if lines[i].strip() in ('---','...'))
 except StopIteration: return {'has_frontmatter':True,'issues':['Missing closing front matter delimiter']}
 keys=set()
 for no,line in enumerate(lines[1:end],2):
  if not line.strip() or line.lstrip().startswith('#'): continue
  if line[0].isspace(): continue
  m=re.match(r'^([A-Za-z_][A-Za-z0-9_-]*)\s*:',line)
  if not m: issues.append(f'Line {no}: expected a top-level key: value'); continue
  key=m.group(1)
  if key in keys: issues.append(f'Line {no}: duplicate key {key}')
  keys.add(key)
 return {'has_frontmatter':True,'keys':sorted(keys),'body_line':end+2,'issues':issues}
def main():
 ap=argparse.ArgumentParser(description='Check Markdown front matter delimiters and top-level keys.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('file'); a=ap.parse_args()
 try:r=validate(Path(a.file).read_text(encoding='utf-8'))
 except OSError as e: print(str(e),file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 1 if r['issues'] else 0
if __name__=='__main__':sys.exit(main())
