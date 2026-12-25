import re
from pathlib import Path

def check(text):
    ports={}; issues=[]
    for i,line in enumerate(text.splitlines(),1):
        m=re.match(r"\s*-\s*['\"]?([^'\"]+)['\"]?\s*(?:#.*)?$",line)
        if not m: continue
        spec=m.group(1).strip()
        # Compose short syntax: HOST:CONTAINER[/protocol] or CONTAINER[/protocol].
        parts=spec.split('/')
        mapping=parts[0].split(':')
        try:
            host=int(mapping[-2] if len(mapping)>=2 else mapping[-1])
        except ValueError:
            continue
        if not 1 <= host <= 65535:
            issues.append({'line':i,'port':host,'message':'Port outside valid TCP/UDP range.'}); continue
        if host in ports:
            issues.append({'line':i,'port':host,'message':f'Host port also appears on line {ports[host]}.'})
        else: ports[host]=i
    return issues

def check_file(path): return check(Path(path).read_text(encoding='utf-8'))


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Find duplicate published host ports in Docker Compose YAML text.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1572' == '1571': result=audit_file(args.input)
        elif '1572' == '1572': result=check_file(args.input)
        elif '1572' == '1573': result=inspect(args.input)
        elif '1572' == '1574': result=detect_file(args.input)
        elif '1572' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1572' == '1576': result=normalize_file(args.input)
        elif '1572' == '1577': result=inventory(args.input)
        elif '1572' == '1578': result=inspect_file(args.input)
        elif '1572' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
