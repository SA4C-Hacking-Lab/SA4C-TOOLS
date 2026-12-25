from pathlib import Path
import argparse,re
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
CHECKS=[('server_tokens','server_tokens\s+on\s*;','Server version tokens are enabled.'),('weak_tls','TLSv1(?:\.0|\.1)?(?:\s|;|$)','Legacy TLS protocol appears enabled.'),('missing_hsts',None,'Strict-Transport-Security header not found.'),('missing_nosniff',None,'X-Content-Type-Options header not found.'),('broad_listen',r'listen\s+0\.0\.0\.0(?::\d+)?','Service listens on all IPv4 interfaces; verify exposure.')]
def audit(text):
 t=text.lower(); out=[]
 for key,pat,msg in CHECKS:
  if pat and __import__('re').search(pat,text,re.I): out.append({'rule':key,'message':msg})
  elif key=='missing_hsts' and 'strict-transport-security' not in t: out.append({'rule':key,'message':msg})
  elif key=='missing_nosniff' and 'x-content-type-options' not in t: out.append({'rule':key,'message':msg})
 return out
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Read-only NGINX configuration checks.')
 p.add_argument('config'); p.add_argument('--json',action='store_true'); a=p.parse_args()
 r=audit(Path(a.config).read_text(errors='replace'))
 import json
 print(json.dumps(r,indent=2) if a.json else ('No configured checks triggered.' if not r else '\n'.join(f"[{x['rule']}] {x['message']}" for x in r)))
if __name__=='__main__': main()
