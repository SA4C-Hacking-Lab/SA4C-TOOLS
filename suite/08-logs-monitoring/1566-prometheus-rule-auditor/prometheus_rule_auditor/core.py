import argparse,pathlib,re,sys
from collections import Counter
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
def audit(text):
 alerts=[]; lines=text.splitlines()
 for i,line in enumerate(lines):
  m=re.match(r'^\s*-\s*alert\s*:\s*[\"\']?([^\"\']+?)[\"\']?\s*$',line)
  if m:
   block='\n'.join(lines[i+1:i+12]); name=m.group(1).strip()
   if not re.search(r'(?m)^\s*expr\s*:',block): alerts.append({'alert':name,'issue':'missing expr','line':i+1})
   if not re.search(r'(?m)^\s*severity\s*:',block): alerts.append({'alert':name,'issue':'missing severity label','line':i+1})
   alerts.append({'alert':name,'issue':'declaration','line':i+1})
 counts=Counter(x['alert'] for x in alerts if x['issue']=='declaration')
 for name,count in counts.items():
  if count>1: alerts.append({'alert':name,'issue':'duplicate alert name','line':0})
 return [x for x in alerts if x['issue']!='declaration']
def main(argv=None):
 p=FooterParser(description='Conservative Prometheus alert rule text audit.'); p.add_argument('file'); a=p.parse_args(argv)
 try: issues=audit(pathlib.Path(a.file).read_text())
 except OSError as e: print(e,file=sys.stderr); return 2
 print('PROMETHEUS RULE AUDIT'); print(f'Findings: {len(issues)}')
 for x in issues: print(f"line {x['line']}: {x['alert']} — {x['issue']}")
 print(FOOTER); return 1 if issues else 0
if __name__=='__main__': raise SystemExit(main())
