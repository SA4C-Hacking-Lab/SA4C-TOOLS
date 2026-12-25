import sqlite3
from pathlib import Path

def explain(db_path, query):
    if not query.lstrip().lower().startswith(('select','with','explain')): raise ValueError('Only SELECT/WITH/EXPLAIN queries are accepted.')
    uri=Path(db_path).resolve().as_uri()+'?mode=ro'
    con=sqlite3.connect(uri,uri=True)
    try:
        rows=con.execute('EXPLAIN QUERY PLAN '+query).fetchall()
        return [{'id':r[0],'parent':r[1],'detail':r[3]} for r in rows]
    finally: con.close()


def main(argv=None):
    import argparse, json, sys
    p=argparse.ArgumentParser(description='Run EXPLAIN QUERY PLAN for a supplied read-only SQLite query.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', nargs='?', help='Database path or input path')
    p.add_argument('--query', help='Read-only SQL SELECT/WITH query to explain')
    p.add_argument('--json', action='store_true', help='Emit machine-readable JSON')
    args=p.parse_args(argv)
    try:
        if '1575' == '1571': result=audit_file(args.input)
        elif '1575' == '1572': result=check_file(args.input)
        elif '1575' == '1573': result=inspect(args.input)
        elif '1575' == '1574': result=detect_file(args.input)
        elif '1575' == '1575':
            
            if not args.input or not args.query: p.error('Provide database path and --query SELECT_SQL')
            result=explain(args.input,args.query)
        elif '1575' == '1576': result=normalize_file(args.input)
        elif '1575' == '1577': result=inventory(args.input)
        elif '1575' == '1578': result=inspect_file(args.input)
        elif '1575' == '1579':
            raw=json.load(open(args.input,encoding='utf-8')); result=audit(raw)
        else: result=report()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f'error: {e}',file=sys.stderr); return 2

if __name__ == '__main__': raise SystemExit(main())
