import re
from pathlib import Path

def inspect(text):
    fields={}; issues=[]
    for i,line in enumerate(text.splitlines(),1):
        s=line.strip()
        if not s or s.startswith(('#',';')) or '=' not in s: continue
        k,v=s.split('=',1); fields.setdefault(k,[]).append(v)
        if k in ('OnCalendar','OnBootSec','OnUnitActiveSec','OnUnitInactiveSec') and not v.strip(): issues.append({'line':i,'message':f'{k} is empty'})
    if not any(k in fields for k in ('OnCalendar','OnBootSec','OnStartupSec','OnUnitActiveSec','OnUnitInactiveSec')):
        issues.append({'line':1,'message':'No timer activation directive found'})
    return {'directives':fields,'issues':issues}

def inspect_file(path): return inspect(Path(path).read_text(encoding='utf-8'))


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Inspect systemd timer unit text for schedule and matching service references.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1578' == '1571': result=audit_file(args.input)
        elif '1578' == '1572': result=check_file(args.input)
        elif '1578' == '1573': result=inspect(args.input)
        elif '1578' == '1574': result=detect_file(args.input)
        elif '1578' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1578' == '1576': result=normalize_file(args.input)
        elif '1578' == '1577': result=inventory(args.input)
        elif '1578' == '1578': result=inspect_file(args.input)
        elif '1578' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
