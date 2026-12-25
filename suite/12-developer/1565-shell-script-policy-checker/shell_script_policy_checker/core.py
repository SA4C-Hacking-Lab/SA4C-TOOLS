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
RULES=[('eval usage',re.compile(r'\beval\s+')) ,('curl piped to shell',re.compile(r'\b(?:curl|wget)\b[^\n]*\|\s*(?:ba)?sh\b')),('error handling disabled',re.compile(r'^\s*set\s+\+e\b'))]
def audit(text):
 out=[]
 for n,line in enumerate(text.splitlines(),1):
  if line.lstrip().startswith('#'): continue
  for label,rx in RULES:
   if rx.search(line): out.append({'line':n,'rule':label})
 return out
def main(argv=None):
 p=FooterParser(description='Static policy checks for shell scripts; findings require human review.'); p.add_argument('file'); a=p.parse_args(argv)
 try: issues=audit(pathlib.Path(a.file).read_text())
 except OSError as e: print(e,file=sys.stderr); return 2
 print('SHELL SCRIPT POLICY AUDIT'); print(f'Findings: {len(issues)}')
 for x in issues: print(f"line {x['line']}: {x['rule']}")
 print(FOOTER); return 1 if issues else 0
if __name__=='__main__': raise SystemExit(main())
