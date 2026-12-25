import argparse,json,re,sys
from pathlib import Path
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
PAT=re.compile(r'CREATE\s+(UNIQUE\s+)?INDEX\s+(?:CONCURRENTLY\s+)?(?:IF\s+NOT\s+EXISTS\s+)?([\w\".]+)\s+ON\s+([\w\".]+)\s*(?:USING\s+(\w+))?\s*\(([^;]+)\)',re.I)
def inventory(sql):
 return [{'unique':bool(m.group(1)),'name':m.group(2),'table':m.group(3),'method':(m.group(4) or 'btree').lower(),'columns':m.group(5).strip()} for m in PAT.finditer(sql)]
def main():
 ap=argparse.ArgumentParser(description='Inventory CREATE INDEX statements using a conservative SQL pattern matcher.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('sql_file'); a=ap.parse_args()
 try: rows=inventory(Path(a.sql_file).read_text())
 except OSError as e: print(e,file=sys.stderr); return 2
 print(json.dumps({'count':len(rows),'indexes':rows},indent=2)); return 0
if __name__=='__main__':sys.exit(main())
