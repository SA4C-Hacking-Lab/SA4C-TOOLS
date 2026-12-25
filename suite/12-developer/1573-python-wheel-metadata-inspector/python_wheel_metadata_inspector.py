import zipfile
from pathlib import Path

def inspect(path):
    with zipfile.ZipFile(path) as z:
        metas=[n for n in z.namelist() if n.endswith('.dist-info/METADATA')]
        if not metas: raise ValueError('Wheel has no .dist-info/METADATA')
        raw=z.read(metas[0]).decode('utf-8','replace')
    fields={}
    for line in raw.splitlines():
        if line.startswith(('Name: ','Version: ','Requires-Python: ','License: ')):
            k,v=line.split(': ',1); fields.setdefault(k,[]).append(v)
    return {'metadata_path':metas[0],'fields':fields,'metadata_bytes':len(raw.encode())}


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Inspect wheel archive metadata without installing or executing package code.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1573' == '1571': result=audit_file(args.input)
        elif '1573' == '1572': result=check_file(args.input)
        elif '1573' == '1573': result=inspect(args.input)
        elif '1573' == '1574': result=detect_file(args.input)
        elif '1573' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1573' == '1576': result=normalize_file(args.input)
        elif '1573' == '1577': result=inventory(args.input)
        elif '1573' == '1578': result=inspect_file(args.input)
        elif '1573' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
