import argparse,json,ssl,hashlib,datetime
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description='Inspect a local PEM X.509 certificate; no network requests are made.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('certificate');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args();pem=Path(a.certificate).read_text(encoding='ascii');der=ssl.PEM_cert_to_DER_cert(pem);decoded=ssl._ssl._test_decode_cert(str(Path(a.certificate).resolve()))
 def dn(seq): return ', '.join(f'{k}={v}' for group in seq for k,v in group)
 end=datetime.datetime.strptime(decoded['notAfter'],'%b %d %H:%M:%S %Y %Z').replace(tzinfo=datetime.timezone.utc);now=datetime.datetime.now(datetime.timezone.utc)
 r={'subject':dn(decoded.get('subject',[])),'issuer':dn(decoded.get('issuer',[])),'not_before':decoded.get('notBefore'),'not_after':decoded.get('notAfter'),'expired':now>end,'sha256_fingerprint':hashlib.sha256(der).hexdigest()}
 print(json.dumps(r,indent=2) if a.json else '\n'.join(f'{k}: {v}' for k,v in r.items()));return 1 if r['expired'] else 0
if __name__=='__main__': raise SystemExit(main())
