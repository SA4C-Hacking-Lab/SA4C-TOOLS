import argparse,json,sys

def analyze(policy):
 directives={}; issues=[]
 for part in policy.split(';'):
  bits=part.strip().split()
  if not bits: continue
  name=bits[0].lower()
  if name in directives: issues.append(f'Duplicate directive: {name}')
  directives[name]=bits[1:]
 for name,values in directives.items():
  if "'unsafe-inline'" in values: issues.append(f'{name} allows unsafe-inline.')
  if "'unsafe-eval'" in values: issues.append(f'{name} allows unsafe-eval.')
  if '*' in values: issues.append(f'{name} allows wildcard source.')
 if 'default-src' not in directives: issues.append('default-src is missing; define a restrictive fallback.')
 if 'object-src' not in directives: issues.append('object-src is missing; consider object-src none.')
 if 'base-uri' not in directives: issues.append('base-uri is missing; consider base-uri self or none.')
 return {'directives':directives,'issues':issues}
def main(argv=None):
 p=argparse.ArgumentParser(description='Analyze a CSP header value.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('policy'); a=p.parse_args(argv); print(json.dumps(analyze(a.policy),indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())