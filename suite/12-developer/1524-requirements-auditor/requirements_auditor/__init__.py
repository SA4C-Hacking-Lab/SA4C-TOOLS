from pathlib import Path
import argparse,re,json
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
def audit(text):
 seen={}; findings=[]
 for n,line in enumerate(text.splitlines(),1):
  s=line.strip()
  if not s or s.startswith('#') or s.startswith('-'): continue
  name=re.split(r'[<>=!~;\[]',s,1)[0].strip()
  if '://' in s or s.startswith(('git+','hg+')): findings.append({'line':n,'rule':'direct_reference','detail':'Direct URL/VCS requirement requires review.'}); continue
  key=name.lower().replace('_','-')
  if key in seen: findings.append({'line':n,'rule':'duplicate','detail':f'Duplicate normalized name; first seen on line {seen[key]}.'})
  else: seen[key]=n
  if not re.search(r'(===|==|~=|>=|<=|!=|>|<)',s): findings.append({'line':n,'rule':'unpinned','detail':'No version constraint specified.'})
 return findings
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Audit Python requirements declarations.')
 p.add_argument('file');p.add_argument('--json',action='store_true');a=p.parse_args();r=audit(Path(a.file).read_text(errors='replace'))
 print(json.dumps(r,indent=2) if a.json else ('No findings.' if not r else '\n'.join(f"Line {x['line']} [{x['rule']}]: {x['detail']}" for x in r)))
if __name__=='__main__':main()
