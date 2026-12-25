import argparse,json,sys
from pathlib import Path

def summarize(data):
 counts={'create':0,'update':0,'delete':0,'replace':0,'no-op':0,'other':0}; resources=[]
 for r in data.get('resource_changes',[]):
  actions=(r.get('change') or {}).get('actions',[]); action='replace' if 'delete' in actions and 'create' in actions else (actions[0] if len(actions)==1 else 'other')
  counts[action]=counts.get(action,0)+1
  resources.append({'address':r.get('address','<unknown>'),'action':action})
 return {'format_version':data.get('format_version'),'terraform_version':data.get('terraform_version'),'counts':counts,'resources':resources}
def main(argv=None):
 p=argparse.ArgumentParser(description='Summarize terraform show -json output; does not apply plans.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('input'); a=p.parse_args(argv)
 try: print(json.dumps(summarize(json.loads(Path(a.input).read_text())),indent=2)); return 0
 except (OSError,json.JSONDecodeError) as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())