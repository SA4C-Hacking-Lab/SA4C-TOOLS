import json
from pathlib import Path

def normalize(obj):
    out=[]
    for c in obj.get('components',[]):
        out.append({'name':c.get('name',''),'version':c.get('version',''),'type':c.get('type',''),'licenses':c.get('licenses',[])})
    for p in obj.get('packages',[]):
        out.append({'name':p.get('name',''),'version':p.get('versionInfo',''),'type':'library','licenses':p.get('licenseConcluded') or p.get('licenseDeclared') or []})
    out.sort(key=lambda x:(x['name'].lower(),x['version']))
    return {'schema':'sa4c-sbom-normalized-v1','component_count':len(out),'components':out}

def normalize_file(path): return normalize(json.loads(Path(path).read_text(encoding='utf-8')))


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Normalize a CycloneDX-like or SPDX-like JSON component list to a stable common JSON shape.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1576' == '1571': result=audit_file(args.input)
        elif '1576' == '1572': result=check_file(args.input)
        elif '1576' == '1573': result=inspect(args.input)
        elif '1576' == '1574': result=detect_file(args.input)
        elif '1576' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1576' == '1576': result=normalize_file(args.input)
        elif '1576' == '1577': result=inventory(args.input)
        elif '1576' == '1578': result=inspect_file(args.input)
        elif '1576' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
