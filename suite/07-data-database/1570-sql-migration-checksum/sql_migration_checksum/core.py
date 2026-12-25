import argparse,hashlib,json,sys
from pathlib import Path
FOOTER="This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥"
class FooterParser(argparse.ArgumentParser):
    def format_help(self):
        rendered = super().format_help().rstrip()
        # Remove argparse's wrapped epilog if a sub-parser inherited one.
        return rendered + "\n\n" + FOOTER + "\n"
class FooterParser(argparse.ArgumentParser):
    def format_help(self):
        rendered = super().format_help().rstrip()
        # Remove argparse's wrapped epilog if a sub-parser inherited one.
        return rendered + "\n\n" + FOOTER + "\n"
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def build(paths): return {'algorithm':'sha256','files':[{'name':p.name,'sha256':digest(p)} for p in sorted(paths,key=lambda x:x.name)]}
def verify(manifest,directory):
 results=[]
 for item in manifest.get('files',[]):
  p=directory/item['name']
  if not p.is_file(): results.append({'name':item['name'],'status':'missing'})
  elif digest(p)!=item['sha256']: results.append({'name':item['name'],'status':'changed'})
  else: results.append({'name':item['name'],'status':'ok'})
 return results
def main(argv=None):
 p=FooterParser(description='Build or verify SQL migration SHA-256 manifests.'); sub=p.add_subparsers(dest='cmd',required=True,parser_class=FooterParser)
 b=sub.add_parser('build'); b.add_argument('directory'); b.add_argument('output')
 v=sub.add_parser('verify'); v.add_argument('manifest'); v.add_argument('directory')
 a=p.parse_args(argv)
 try:
  if a.cmd=='build':
   files=sorted(Path(a.directory).glob('*.sql')); Path(a.output).write_text(json.dumps(build(files),indent=2)+'\n'); print(f'Wrote manifest for {len(files)} SQL files.')
  else:
   res=verify(json.loads(Path(a.manifest).read_text()),Path(a.directory)); [print(f"{x['status']}: {x['name']}") for x in res]
   print(FOOTER); return 1 if any(x['status']!='ok' for x in res) else 0
 except (OSError,KeyError,json.JSONDecodeError) as e: print(f'ERROR: {e}',file=sys.stderr); return 2
 print(FOOTER); return 0
if __name__=='__main__': raise SystemExit(main())
