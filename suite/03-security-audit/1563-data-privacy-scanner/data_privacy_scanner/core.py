import argparse,csv,re,sys
from pathlib import Path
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
PATTERNS={'email':re.compile(r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b'),'phone':re.compile(r'(?<!\w)(?:\+?\d[\d .()/-]{7,}\d)(?!\w)'),'payment_card':re.compile(r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)')}
def scan_rows(rows):
 hits=[]
 for rn,row in enumerate(rows,2):
  for col,val in row.items():
   for kind,rx in PATTERNS.items():
    if rx.search(str(val or '')): hits.append({'row':rn,'column':col,'type':kind})
 return hits
def main(argv=None):
 p=FooterParser(description='Detect likely sensitive patterns in CSV without displaying values.'); p.add_argument('file'); a=p.parse_args(argv)
 try:
  with open(a.file,encoding='utf-8-sig',newline='') as f: hits=scan_rows(csv.DictReader(f))
 except (OSError,csv.Error) as e: print(f'ERROR: {e}',file=sys.stderr); return 2
 print('DATA PRIVACY SCAN'); print(f'Potential matches: {len(hits)}')
 for h in hits: print(f"row {h['row']} | column {h['column']} | {h['type']}")
 print('Values are intentionally not displayed.'); print(FOOTER); return 0
if __name__=='__main__': raise SystemExit(main())
