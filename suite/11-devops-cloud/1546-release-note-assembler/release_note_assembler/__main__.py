import argparse,json
from pathlib import Path
CATS=('Added','Changed','Fixed','Security','Deprecated','Removed')
def main():
 p=argparse.ArgumentParser(description='Assemble Markdown release notes from a categorized JSON change log.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('input',help='JSON array of {category, description} objects');p.add_argument('--version',default='Unreleased');p.add_argument('--output',help='write Markdown to this file');p.add_argument('--json',action='store_true',help='validate and print normalized JSON');a=p.parse_args();data=json.loads(Path(a.input).read_text(encoding='utf-8'))
 if not isinstance(data,list): p.error('input must be a JSON array')
 for x in data:
  if not isinstance(x,dict) or x.get('category') not in CATS or not isinstance(x.get('description'),str) or not x['description'].strip(): p.error('each item needs a valid category and non-empty description')
 if a.json: out=json.dumps(data,indent=2,ensure_ascii=False)
 else:
  out=f'# {a.version}\n'
  for c in CATS:
   items=[x['description'].strip() for x in data if x['category']==c]
   if items: out+='\n## '+c+'\n'+''.join(f'- {v}\n' for v in items)
 if a.output: Path(a.output).write_text(out+'\n',encoding='utf-8')
 else: print(out)
 return 0
if __name__=='__main__': raise SystemExit(main())
