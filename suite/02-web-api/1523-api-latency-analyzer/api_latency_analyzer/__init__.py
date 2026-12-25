from pathlib import Path
import argparse,csv,math,json
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
def percentile(v,p):
 if not v:return None
 s=sorted(v); x=(len(s)-1)*p; lo=math.floor(x); hi=math.ceil(x)
 return s[lo]+(s[hi]-s[lo])*(x-lo)
def analyze(rows,duration='duration_ms',status='status'):
 vals=[]; errors=0; total=0
 for row in rows:
  try: d=float(row[duration])
  except (KeyError,ValueError,TypeError): continue
  if d<0: continue
  total+=1; vals.append(d)
  try: code=int(row[status])
  except (KeyError,ValueError,TypeError): code=0
  if code>=400: errors+=1
 return {'samples':total,'mean_ms':sum(vals)/len(vals) if vals else None,'p50_ms':percentile(vals,.50),'p90_ms':percentile(vals,.90),'p95_ms':percentile(vals,.95),'p99_ms':percentile(vals,.99),'error_rate':errors/total if total else None}
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Analyze API request latency from CSV.')
 p.add_argument('csv_file'); p.add_argument('--duration',default='duration_ms'); p.add_argument('--status',default='status'); p.add_argument('--json',action='store_true'); a=p.parse_args()
 with open(a.csv_file,newline='',encoding='utf-8-sig') as f:r=analyze(csv.DictReader(f),a.duration,a.status)
 print(json.dumps(r,indent=2) if a.json else '\n'.join(f'{k}: {v}' for k,v in r.items()))
if __name__=='__main__':main()
