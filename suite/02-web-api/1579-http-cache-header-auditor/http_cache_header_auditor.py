def audit(headers):
    h={str(k).lower():str(v).strip() for k,v in headers.items()}; out=[]
    cc=h.get('cache-control','').lower()
    if not cc: out.append({'severity':'INFO','message':'Cache-Control header is absent.'})
    if 'no-store' not in cc and ('set-cookie' in h or 'authorization' in h.get('vary','').lower()):
        out.append({'severity':'WARN','message':'Personalized response may need an explicit private/no-store cache policy.'})
    if 'public' in cc and ('set-cookie' in h or 'private' in cc):
        out.append({'severity':'HIGH','message':'Potentially conflicting public caching with personalized/private response indicators.'})
    if 'max-age=0' in cc and 'immutable' in cc: out.append({'severity':'WARN','message':'max-age=0 and immutable are an unusual combination.'})
    return out


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Review HTTP response headers for cache-control consistency and common sensitive-content risks.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Input path or directory (where applicable)')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1579' == '1571': result=audit_file(args.input)
        elif '1579' == '1572': result=check_file(args.input)
        elif '1579' == '1573': result=inspect(args.input)
        elif '1579' == '1574': result=detect_file(args.input)
        elif '1579' == '1575':
            p.error('Use the Python API explain(db_path, query); CLI requires an explicit query in a future integration.')
        elif '1579' == '1576': result=normalize_file(args.input)
        elif '1579' == '1577': result=inventory(args.input)
        elif '1579' == '1578': result=inspect_file(args.input)
        elif '1579' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
