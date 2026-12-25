import argparse,json,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def audit(value):
 bits=[x.strip() for x in value.split(';')]; nameval=bits[0]; attrs={x.split('=',1)[0].strip().lower():x.split('=',1)[1].strip() if '=' in x else True for x in bits[1:] if x}
 issues=[]
 if 'secure' not in attrs: issues.append('Missing Secure')
 if 'httponly' not in attrs: issues.append('Missing HttpOnly')
 if 'samesite' not in attrs: issues.append('Missing SameSite')
 elif str(attrs['samesite']).lower() not in ('strict','lax','none'): issues.append('Invalid SameSite value')
 if str(attrs.get('samesite','')).lower()=='none' and 'secure' not in attrs: issues.append('SameSite=None requires Secure')
 return {'cookie':nameval.split('=',1)[0],'attributes':sorted(attrs),'issues':issues}
def main():
 ap=argparse.ArgumentParser(description='Audit Set-Cookie header values supplied as text or one per file line.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('source'); a=ap.parse_args()
 try:
  p=Path(a.source); vals=p.read_text().splitlines() if p.is_file() else [a.source]
 except OSError as e: print(e,file=sys.stderr); return 2
 rows=[audit(v) for v in vals if v.strip() and not v.lstrip().startswith('#')]; print(json.dumps({'cookies':rows,'issue_count':sum(len(x['issues']) for x in rows)},indent=2)); return 1 if any(x['issues'] for x in rows) else 0
if __name__=='__main__':sys.exit(main())
