from pathlib import Path

def detect(data):
    if data.startswith(b'\xef\xbb\xbf'): return {'encoding':'utf-8-sig','confidence':'high','reason':'UTF-8 BOM'}
    if data.startswith(b'\xff\xfe'): return {'encoding':'utf-16-le','confidence':'high','reason':'UTF-16 LE BOM'}
    if data.startswith(b'\xfe\xff'): return {'encoding':'utf-16-be','confidence':'high','reason':'UTF-16 BE BOM'}
    try: data.decode('utf-8'); return {'encoding':'utf-8','confidence':'medium','reason':'Strict UTF-8 decode succeeded'}
    except UnicodeDecodeError: pass
    for enc in ('cp1252','latin-1'):
        try: data.decode(enc); return {'encoding':enc,'confidence':'low','reason':'Fallback single-byte decode succeeded'}
        except UnicodeDecodeError: continue
    return {'encoding':None,'confidence':'none','reason':'No supported decoding succeeded'}

def detect_file(path): return detect(Path(path).read_bytes())


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Estimate common text encodings for CSV files using BOM and strict decoding.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1574' == '1571': result=audit_file(args.input)
        elif '1574' == '1572': result=check_file(args.input)
        elif '1574' == '1573': result=inspect(args.input)
        elif '1574' == '1574': result=detect_file(args.input)
        elif '1574' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1574' == '1576': result=normalize_file(args.input)
        elif '1574' == '1577': result=inventory(args.input)
        elif '1574' == '1578': result=inspect_file(args.input)
        elif '1574' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
