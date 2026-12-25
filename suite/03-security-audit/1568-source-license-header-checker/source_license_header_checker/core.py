import argparse,pathlib,sys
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
def has_header(text,marker):
 opening='\n'.join(text.splitlines()[:15]).lower(); return marker.lower() in opening
def main(argv=None):
 p=FooterParser(description='Check source files for a required license marker.'); p.add_argument('paths',nargs='+'); p.add_argument('--marker',default='SPDX-License-Identifier:'); a=p.parse_args(argv)
 missing=[]
 for raw in a.paths:
  path=pathlib.Path(raw)
  if path.is_file() and not has_header(path.read_text(errors='replace'),a.marker): missing.append(str(path))
 print('SOURCE LICENSE HEADER CHECK'); print(f'Missing: {len(missing)}')
 for x in missing: print('- '+x)
 print(FOOTER); return 1 if missing else 0
if __name__=='__main__': raise SystemExit(main())
