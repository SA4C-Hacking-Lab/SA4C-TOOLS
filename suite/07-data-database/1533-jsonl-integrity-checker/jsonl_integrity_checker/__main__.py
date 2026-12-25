import argparse, hashlib, json, pathlib
FOOTER = 'Examples:\npython -m jsonl_integrity_checker events.jsonl --sha256\npython -m jsonl_integrity_checker events.jsonl --max-errors 10\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'

def inspect(path):
    raw=pathlib.Path(path).read_bytes(); errors=[]; count=0
    for n,line in enumerate(raw.splitlines(),1):
        if not line.strip(): continue
        try:
            value=json.loads(line)
            if not isinstance(value,dict): errors.append((n,'record is not a JSON object'))
            count+=1
        except (json.JSONDecodeError,UnicodeDecodeError) as e: errors.append((n,str(e)))
    return count,errors,hashlib.sha256(raw).hexdigest()
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Check JSONL syntax, object records and file digest.'); p.add_argument('file'); p.add_argument('--sha256',action='store_true',help='Print SHA-256 digest'); p.add_argument('--max-errors',type=int,default=50); p.add_argument('--version',action='version',version='jsonl-integrity-checker 0.1.0'); a=p.parse_args(); n,errs,d=inspect(a.file)
    print(f'Records: {n} | Errors: {len(errs)}')
    for line,msg in errs[:max(0,a.max_errors)]: print(f'Line {line}: {msg}')
    if a.sha256: print(f'SHA-256: {d}')
    return 1 if errs else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
