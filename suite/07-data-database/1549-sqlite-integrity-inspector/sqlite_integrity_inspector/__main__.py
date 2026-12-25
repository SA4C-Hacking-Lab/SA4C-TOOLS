import argparse,json,sqlite3
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description='Run SQLite integrity and foreign-key checks using a read-only connection.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('database');p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args();uri=Path(a.database).resolve().as_uri()+'?mode=ro'
 con=sqlite3.connect(uri,uri=True)
 try:
  integrity=[x[0] for x in con.execute('PRAGMA integrity_check')];fk=[list(x) for x in con.execute('PRAGMA foreign_key_check')]
 finally: con.close()
 r={'integrity_check':integrity,'foreign_key_violations':fk,'ok':integrity==['ok'] and not fk}
 print(json.dumps(r,indent=2) if a.json else f"Integrity: {'PASS' if integrity==['ok'] else 'FAIL'}\nForeign-key violations: {len(fk)}\nResult: {'PASS' if r['ok'] else 'REVIEW'}")
 return 0 if r['ok'] else 1
if __name__=='__main__': raise SystemExit(main())
