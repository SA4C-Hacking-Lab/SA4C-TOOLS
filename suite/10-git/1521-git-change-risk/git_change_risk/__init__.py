from pathlib import Path
import argparse,re
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
RISK=re.compile(r'(^|/)(\.github/workflows/|secrets?/|credentials?/|\.env($|\.)|.*\.pem$|.*\.key$)',re.I)
def analyze(text):
 files=[]; adds=dels=0; current=None
 for line in text.splitlines():
  if line.startswith('+++ b/'):
   current=line[6:]; files.append(current)
  elif line.startswith('+') and not line.startswith('+++'): adds+=1
  elif line.startswith('-') and not line.startswith('---'): dels+=1
 return {'files':len(set(files)),'additions':adds,'deletions':dels,'risk_paths':sorted({f for f in files if RISK.search(f)}),'changed_paths':sorted(set(files))}
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Summarize a Git unified diff export.')
 p.add_argument('diff'); p.add_argument('--json',action='store_true',help='Emit JSON')
 a=p.parse_args(); r=analyze(Path(a.diff).read_text(errors='replace'))
 import json
 print(json.dumps(r,indent=2) if a.json else f"Changed files: {r['files']}\nAdditions: {r['additions']}\nDeletions: {r['deletions']}\nRisk-signaling paths: {len(r['risk_paths'])}\n"+'\n'.join('  '+x for x in r['risk_paths']))
if __name__=='__main__': main()
