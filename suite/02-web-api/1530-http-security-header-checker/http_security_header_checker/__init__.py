from pathlib import Path
import argparse,json
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
REQUIRED={'strict-transport-security':'HSTS header is absent.','content-security-policy':'CSP header is absent.','x-content-type-options':'X-Content-Type-Options is absent.','referrer-policy':'Referrer-Policy is absent.','permissions-policy':'Permissions-Policy is absent.'}
def parse(text):
 h={}
 for line in text.splitlines():
  if ':' in line and not line.lstrip().startswith('#'):
   k,v=line.split(':',1);h[k.strip().lower()]=v.strip()
 return h
def check(text):
 h=parse(text);return {'present':sorted(k for k in REQUIRED if k in h),'missing':[{'header':k,'message':v} for k,v in REQUIRED.items() if k not in h],'values':{k:h[k] for k in REQUIRED if k in h}}
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Check supplied HTTP response headers; no requests are sent.')
 p.add_argument('headers_file');p.add_argument('--json',action='store_true');a=p.parse_args();r=check(Path(a.headers_file).read_text(errors='replace'))
 print(json.dumps(r,indent=2) if a.json else f"Present: {len(r['present'])}/5\n"+'\n'.join(f"Missing {x['header']}: {x['message']}" for x in r['missing']))
if __name__=='__main__':main()
