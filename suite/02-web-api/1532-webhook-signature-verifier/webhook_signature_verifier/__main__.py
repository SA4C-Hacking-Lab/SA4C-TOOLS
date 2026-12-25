import argparse, hashlib, hmac, pathlib, sys
FOOTER = 'Examples:\npython -m webhook_signature_verifier payload.bin --secret "$WEBHOOK_SECRET" --signature "sha256=<hex-digest>"\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'

def verify(payload, secret, signature):
    supplied=signature.strip()
    if supplied.lower().startswith('sha256='): supplied=supplied.split('=',1)[1]
    expected=hmac.new(secret.encode(),payload,hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,supplied.lower())
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Verify an HMAC-SHA256 webhook signature locally.'); p.add_argument('payload',help='Raw payload file'); p.add_argument('--secret',required=True,help='Shared secret (avoid shell history; use a protected environment)'); p.add_argument('--signature',required=True,help='Hex digest or sha256= digest'); p.add_argument('--version',action='version',version='webhook-signature-verifier 0.1.0'); a=p.parse_args()
    ok=verify(pathlib.Path(a.payload).read_bytes(),a.secret,a.signature); print('Signature: VALID' if ok else 'Signature: INVALID'); return 0 if ok else 2
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
