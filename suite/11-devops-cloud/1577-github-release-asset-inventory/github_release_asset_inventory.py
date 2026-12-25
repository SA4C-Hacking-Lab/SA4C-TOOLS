import hashlib
from pathlib import Path

def inventory(directory):
    base=Path(directory).resolve(); items=[]
    for p in sorted(x for x in base.rglob('*') if x.is_file()):
        h=hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
        items.append({'path':p.relative_to(base).as_posix(),'size':p.stat().st_size,'sha256':h.hexdigest()})
    return {'root':base.name,'file_count':len(items),'files':items}


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Create a deterministic inventory of files and SHA-256 hashes in a release directory.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1577' == '1571': result=audit_file(args.input)
        elif '1577' == '1572': result=check_file(args.input)
        elif '1577' == '1573': result=inspect(args.input)
        elif '1577' == '1574': result=detect_file(args.input)
        elif '1577' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1577' == '1576': result=normalize_file(args.input)
        elif '1577' == '1577': result=inventory(args.input)
        elif '1577' == '1578': result=inspect_file(args.input)
        elif '1577' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
