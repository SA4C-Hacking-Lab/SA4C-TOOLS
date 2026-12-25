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
def summarize(doc):
 spans=doc.get('spans',[]) if isinstance(doc,dict) else []
 services=set(); errors=0; durations=[]
 for s in spans:
  if not isinstance(s,dict): continue
  if s.get('serviceName'): services.add(s['serviceName'])
  if str(s.get('status',{}).get('code','')).upper() in ('ERROR','2'): errors+=1
  try:
   start=int(s.get('startTimeUnixNano',0)); end=int(s.get('endTimeUnixNano',0))
   if end>=start and start: durations.append((end-start)/1_000_000)
  except (TypeError,ValueError): pass
 return {'span_count':len(spans),'services':sorted(services),'error_spans':errors,'duration_ms_total':round(sum(durations),3),'duration_samples':len(durations)}
def main(argv=None):
 p=FooterParser(description='Summarize a local OpenTelemetry JSON trace export.'); p.add_argument('file'); a=p.parse_args(argv)
 try: result=summarize(json.loads(Path(a.file).read_text()))
 except (OSError,json.JSONDecodeError) as e: print(f'ERROR: {e}',file=sys.stderr); return 2
 print('OPENTELEMETRY TRACE SUMMARY'); print(json.dumps(result,indent=2)); print(FOOTER); return 0
if __name__=='__main__': raise SystemExit(main())
