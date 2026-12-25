import argparse,json,re,sys
from urllib.parse import urlsplit,parse_qsl

def lint(dsn):
 issues=[]
 try: u=urlsplit(dsn)
 except ValueError: return ['Invalid connection URL.']
 if u.scheme not in {'postgres','postgresql'}: issues.append('Scheme should be postgres or postgresql.')
 if not u.hostname: issues.append('Hostname is missing.')
 if u.username is None: issues.append('Username is missing.')
 if u.password is None: issues.append('Password is absent; confirm external authentication is intended.')
 if u.port and not 1<=u.port<=65535: issues.append('Port is outside valid TCP range.')
 if u.fragment: issues.append('URL fragment is unusual and should be removed.')
 for k,v in parse_qsl(u.query):
  if k.lower() in {'sslmode'} and v.lower() in {'disable','allow','prefer'}: issues.append('sslmode is weaker than verify-full/verify-ca; review deployment policy.')
 return issues
def main(argv=None):
 p=argparse.ArgumentParser(description='Lint PostgreSQL DSNs; credentials are never echoed.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('dsn',help='Connection URL (avoid shell history; use a protected input method)'); a=p.parse_args(argv)
 issues=lint(a.dsn); print(json.dumps({'valid':not issues,'issues':issues},indent=2)); return 1 if issues else 0
if __name__=='__main__': raise SystemExit(main())