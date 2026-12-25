import argparse,pathlib,re,sys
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
 checks=[('ssh_pwauth enabled',r'(?m)^\s*ssh_pwauth\s*:\s*(?:true|yes|1)\s*$'),('root password login enabled',r'(?m)^\s*disable_root\s*:\s*(?:false|no|0)\s*$'),('password authentication setting missing',None)]
 out=[]
 for label,rx in checks:
  if rx and re.search(rx,text,re.I): out.append(label)
 if not re.search(r'(?m)^\s*ssh_pwauth\s*:',text): out.append('ssh_pwauth not explicitly set')
 if not re.search(r'(?m)^\s*disable_root\s*:',text): out.append('disable_root not explicitly set')
 return out
def main(argv=None):
 p=FooterParser(description='Static cloud-init security configuration review.'); p.add_argument('file'); a=p.parse_args(argv)
 try: issues=audit(pathlib.Path(a.file).read_text())
 except OSError as e: print(e,file=sys.stderr); return 2
 print('CLOUD-INIT CONFIG AUDIT'); print('Findings: '+str(len(issues)))
 for x in issues: print('- '+x)
 print(FOOTER); return 1 if issues else 0
if __name__=='__main__': raise SystemExit(main())
