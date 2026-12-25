import argparse,json,sys
from pathlib import Path

def validate_line(obj, required, types):
 errors=[]
 for key in required:
  if key not in obj: errors.append(f'Missing required key: {key}')
 for key,typ in types.items():
  if key in obj and not isinstance(obj[key],typ): errors.append(f'{key} must be {typ.__name__}')
 return errors
def validate(text, required=('timestamp','level','message')):
 findings=[]
 for n,line in enumerate(text.splitlines(),1):
  if not line.strip(): continue
  try: obj=json.loads(line)
  except json.JSONDecodeError as e: findings.append({'line':n,'errors':[f'Invalid JSON: {e.msg}']}); continue
  if not isinstance(obj,dict): findings.append({'line':n,'errors':['Each log record must be a JSON object.']}); continue
  errors=validate_line(obj,required,{'timestamp':str,'level':str,'message':str})
  if errors: findings.append({'line':n,'errors':errors})
 return findings
def main(argv=None):
 p=argparse.ArgumentParser(description='Validate JSON Lines structured logs.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('input'); p.add_argument('--required',default='timestamp,level,message'); a=p.parse_args(argv)
 try: findings=validate(Path(a.input).read_text(),tuple(x for x in a.required.split(',') if x)); print(json.dumps({'valid':not findings,'findings':findings},indent=2)); return 1 if findings else 0
 except OSError as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())