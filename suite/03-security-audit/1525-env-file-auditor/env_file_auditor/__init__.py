from pathlib import Path
import argparse,os,re,json,stat
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
def audit(text,mode=None):
 seen={}; out=[]
 for n,line in enumerate(text.splitlines(),1):
  s=line.strip()
  if not s or s.startswith('#'):continue
  m=re.match(r'(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=',s)
  if not m: out.append({'line':n,'rule':'malformed','message':'Expected KEY=value assignment.'});continue
  k=m.group(1)
  if k in seen:out.append({'line':n,'rule':'duplicate_key','message':f'Key {k} also appears on line {seen[k]}.'})
  else:seen[k]=n
 if mode is not None and mode & 0o077:out.append({'line':None,'rule':'permissive_mode','message':f'File mode {mode:04o} grants group/other permissions.'})
 return out
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Audit dotenv syntax without revealing values.')
 p.add_argument('file');p.add_argument('--check-mode',action='store_true');p.add_argument('--json',action='store_true');a=p.parse_args()
 path=Path(a.file); mode=stat.S_IMODE(path.stat().st_mode) if a.check_mode else None
 r=audit(path.read_text(errors='replace'),mode)
 print(json.dumps(r,indent=2) if a.json else ('No findings.' if not r else '\n'.join(f"[{x['rule']}] {x['message']}" for x in r)))
if __name__=='__main__':main()
