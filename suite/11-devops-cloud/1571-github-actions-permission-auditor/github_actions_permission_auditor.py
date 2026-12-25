import re
from pathlib import Path

def audit(text):
    findings=[]
    if not re.search(r'(?m)^permissions\s*:', text):
        findings.append({'severity':'HIGH','line':1,'message':'Workflow has no explicit permissions block; consider least-privilege permissions.'})
    for i,line in enumerate(text.splitlines(),1):
        m=re.match(r'\s*([A-Za-z0-9_-]+)\s*:\s*(write-all|write)\s*(?:#.*)?$',line)
        if m and m.group(2)=='write-all': findings.append({'severity':'HIGH','line':i,'message':'Broad write-all permission detected.'})
        if re.match(r'\s*permissions\s*:\s*write-all',line): findings.append({'severity':'HIGH','line':i,'message':'Global write-all permission detected.'})
    return findings

def audit_file(path): return audit(Path(path).read_text(encoding='utf-8'))


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Audit GitHub Actions workflow permissions and flag broad write access.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1571' == '1571': result=audit_file(args.input)
        elif '1571' == '1572': result=check_file(args.input)
        elif '1571' == '1573': result=inspect(args.input)
        elif '1571' == '1574': result=detect_file(args.input)
        elif '1571' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1571' == '1576': result=normalize_file(args.input)
        elif '1571' == '1577': result=inventory(args.input)
        elif '1571' == '1578': result=inspect_file(args.input)
        elif '1571' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
