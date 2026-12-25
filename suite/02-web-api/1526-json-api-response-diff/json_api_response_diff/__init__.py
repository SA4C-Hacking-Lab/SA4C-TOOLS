from pathlib import Path
import argparse,json
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
def flatten(x,p='',mask=()):
 out={}
 if isinstance(x,dict):
  for k,v in x.items():
   q=f'{p}.{k}' if p else k
   out.update(flatten('[REDACTED]' if k.lower() in mask else v,q,mask))
 elif isinstance(x,list):
  out[p+'[]']=f'array[{len(x)}]'
 else:out[p]=type(x).__name__
 return out
def compare(a,b,mask=()):
 x=flatten(a,mask=mask);y=flatten(b,mask=mask)
 return {'added':sorted(y.keys()-x.keys()),'removed':sorted(x.keys()-y.keys()),'type_changed':sorted(k for k in x.keys()&y.keys() if x[k]!=y[k])}
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Compare JSON API response shapes.')
 p.add_argument('old');p.add_argument('new');p.add_argument('--mask',default='password,token,secret,email');p.add_argument('--json',action='store_true');a=p.parse_args()
 m=tuple(s.strip().lower() for s in a.mask.split(',') if s.strip())
 r=compare(json.loads(Path(a.old).read_text()),json.loads(Path(a.new).read_text()),m)
 print(json.dumps(r,indent=2) if a.json else '\n'.join(f"{k}: {', '.join(v) or 'none'}" for k,v in r.items()))
if __name__=='__main__':main()
