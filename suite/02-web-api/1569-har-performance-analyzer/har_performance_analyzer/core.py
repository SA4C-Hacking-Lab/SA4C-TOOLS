import argparse,json,sys
from pathlib import Path
FOOTER="This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥"
class FooterParser(argparse.ArgumentParser):
    def format_help(self):
        rendered = super().format_help().rstrip()
        # Remove argparse's wrapped epilog if a sub-parser inherited one.
        return rendered + "\n\n" + FOOTER + "\n"
class FooterParser(argparse.ArgumentParser):
    def format_help(self):
        rendered = super().format_help().rstrip()
        # Remove argparse's wrapped epilog if a sub-parser inherited one.
        return rendered + "\n\n" + FOOTER + "\n"
def analyze(doc):
 entries=doc.get('log',{}).get('entries',[]); sizes=[]; statuses={}; slow=[]
 for e in entries:
  r=e.get('response',{}); status=str(r.get('status','unknown')); statuses[status]=statuses.get(status,0)+1
  try: sizes.append(max(0,int(r.get('bodySize',0))))
  except (TypeError,ValueError): pass
  try: slow.append((float(e.get('time',0)),e.get('request',{}).get('url','')))
  except (TypeError,ValueError): pass
 return {'request_count':len(entries),'status_counts':statuses,'transfer_bytes':sum(sizes),'slowest_requests':[{'duration_ms':round(t,2),'url':u} for t,u in sorted(slow,reverse=True)[:5]]}
def main(argv=None):
 p=FooterParser(description='Analyze a local HTTP Archive (HAR) JSON file.'); p.add_argument('file'); a=p.parse_args(argv)
 try: out=analyze(json.loads(Path(a.file).read_text()))
 except (OSError,json.JSONDecodeError) as e: print(f'ERROR: {e}',file=sys.stderr); return 2
 print('HAR PERFORMANCE SUMMARY'); print(json.dumps(out,indent=2)); print(FOOTER); return 0
if __name__=='__main__': raise SystemExit(main())
