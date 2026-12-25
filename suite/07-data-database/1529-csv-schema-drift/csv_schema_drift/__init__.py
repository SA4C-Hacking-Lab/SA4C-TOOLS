from pathlib import Path
import argparse,csv,json
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
def infer(v):
 vals=[x for x in v if x!='']
 if not vals:return 'empty'
 def isint(x):
  try:int(x);return True
  except ValueError:return False
 def isfloat(x):
  try:float(x);return True
  except ValueError:return False
 if all(isint(x) for x in vals):return 'integer'
 if all(isfloat(x) for x in vals):return 'number'
 if all(x.lower() in ('true','false') for x in vals):return 'boolean'
 return 'string'
def profile(path):
 with open(path,newline='',encoding='utf-8-sig') as f:
  r=csv.DictReader(f); rows=list(r); return {k:infer([x.get(k,'') or '' for x in rows]) for k in (r.fieldnames or [])}
def compare(a,b):
 return {'added':sorted(b.keys()-a.keys()),'removed':sorted(a.keys()-b.keys()),'type_changed':{k:[a[k],b[k]] for k in sorted(a.keys()&b.keys()) if a[k]!=b[k]},'before':a,'after':b}
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Detect CSV schema drift between snapshots.')
 p.add_argument('before');p.add_argument('after');p.add_argument('--json',action='store_true');a=p.parse_args();r=compare(profile(a.before),profile(a.after))
 print(json.dumps(r,indent=2) if a.json else f"Added: {r['added']}\nRemoved: {r['removed']}\nType changes: {r['type_changed']}")
if __name__=='__main__':main()
