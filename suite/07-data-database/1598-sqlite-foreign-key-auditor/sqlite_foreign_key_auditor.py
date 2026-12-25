import argparse,json,sqlite3,sys
def audit(path):
 c=sqlite3.connect("file:"+path+"?mode=ro",uri=True)
 try:
  tables=[x[0] for x in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")]; refs={t:len(c.execute('pragma foreign_key_list("'+t.replace('"','""')+'")').fetchall()) for t in tables}; return {"foreign_keys_enabled_for_audit_connection":bool(c.execute("pragma foreign_keys").fetchone()[0]),"foreign_key_counts":refs}
 finally: c.close()
def main():
 p=argparse.ArgumentParser(description="Read-only SQLite foreign-key schema audit."); p.add_argument("database"); a=p.parse_args(); print(json.dumps(audit(a.database),indent=2)); return 0
if __name__=="__main__": sys.exit(main())
