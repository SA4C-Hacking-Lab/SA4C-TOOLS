import argparse,json,sys
from pathlib import Path
REQUIRED={'name':str,'type':str}
def validate(data):
 if isinstance(data,dict): data=data.get('metrics',[])
 if not isinstance(data,list): return [{'index':None,'message':'Expected a list or an object with a metrics list.'}]
 errors=[]
 for i,item in enumerate(data):
  if not isinstance(item,dict): errors.append({'index':i,'message':'Metric must be an object.'}); continue
  for key,typ in REQUIRED.items():
   if not isinstance(item.get(key),typ) or not item.get(key): errors.append({'index':i,'message':f'Missing or invalid {key}.'})
  if item.get('type') not in {'gauge','sum','histogram','exponential_histogram','summary'}: errors.append({'index':i,'message':'Unknown metric type; expected an OTel metric data type.'})
  if 'unit' in item and not isinstance(item['unit'],str): errors.append({'index':i,'message':'unit must be a string.'})
 return errors
def main(argv=None):
 p=argparse.ArgumentParser(description='Validate a JSON metric inventory.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('input'); a=p.parse_args(argv)
 try: errors=validate(json.loads(Path(a.input).read_text())); print(json.dumps({'valid':not errors,'errors':errors},indent=2)); return 1 if errors else 0
 except (OSError,json.JSONDecodeError) as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())