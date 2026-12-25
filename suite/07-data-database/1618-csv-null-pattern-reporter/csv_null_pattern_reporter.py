import argparse,csv,json,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def report(text,null_tokens=('NULL','null','NA','N/A')):
 rows=list(csv.DictReader(text.splitlines())); fields=list(rows[0].keys()) if rows else []
 result={}
 for f in fields:
  vals=[(r.get(f) or '').strip() for r in rows]; result[f]={'empty':sum(v=='' for v in vals),'null_tokens':sum(v in null_tokens for v in vals),'rows':len(vals)}
 return {'row_count':len(rows),'columns':result}
def main():
 p=argparse.ArgumentParser(description='Summarize missing-value patterns in CSV columns.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--null-token',action='append',default=[]); a=p.parse_args()
 try: r=report(open(a.file,encoding='utf-8-sig',newline='').read(),tuple(a.null_token) or ('NULL','null','NA','N/A'))
 except (OSError,UnicodeError,csv.Error) as e: print(e,file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 0
if __name__=='__main__': sys.exit(main())
