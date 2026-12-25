import importlib.metadata as md

def report():
    rows=[]
    for d in md.distributions():
        name=d.metadata.get('Name') or 'unknown'
        lic=d.metadata.get('License') or ''
        classifiers=[x for x in d.metadata.get_all('Classifier') or [] if x.startswith('License ::')]
        rows.append({'name':name,'version':d.version,'license':lic,'license_classifiers':classifiers})
    rows.sort(key=lambda x:x['name'].lower())
    return {'distribution_count':len(rows),'distributions':rows}


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Summarize installed Python distribution license metadata without importing packages.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1580' == '1571': result=audit_file(args.input)
        elif '1580' == '1572': result=check_file(args.input)
        elif '1580' == '1573': result=inspect(args.input)
        elif '1580' == '1574': result=detect_file(args.input)
        elif '1580' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1580' == '1576': result=normalize_file(args.input)
        elif '1580' == '1577': result=inventory(args.input)
        elif '1580' == '1578': result=inspect_file(args.input)
        elif '1580' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
