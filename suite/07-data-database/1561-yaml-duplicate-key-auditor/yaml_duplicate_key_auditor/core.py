import argparse, pathlib, re, sys
FOOTER = "This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥"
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
def find_duplicates(text):
    stacks=[{}]
    found=[]
    for no,line in enumerate(text.splitlines(),1):
        if not line.strip() or line.lstrip().startswith('#') or line.lstrip().startswith('- '): continue
        indent=len(line)-len(line.lstrip(' ')); body=line.strip()
        if ':' not in body: continue
        key=body.split(':',1)[0].strip().strip('\"\'')
        if not key or key.startswith('{') or key.startswith('['): continue
        while len(stacks)>indent+1: stacks.pop()
        while len(stacks)<indent+1: stacks.append({})
        scope=stacks[indent]
        if key in scope: found.append({'line':no,'key':key,'first_line':scope[key]})
        else: scope[key]=no
    return found
def main(argv=None):
    p=FooterParser(description='Find repeated YAML mapping keys (conservative text scan).'); p.add_argument('file'); p.add_argument('--strict',action='store_true',help='Exit 1 when duplicates are found'); a=p.parse_args(argv)
    try: issues=find_duplicates(pathlib.Path(a.file).read_text(encoding='utf-8'))
    except OSError as e: print(f'ERROR: {e}',file=sys.stderr); return 2
    print('YAML DUPLICATE KEY AUDIT'); print(f'Duplicates: {len(issues)}')
    for x in issues: print(f"line {x['line']}: {x['key']!r} (first at line {x['first_line']})")
    print(FOOTER); return 1 if issues and a.strict else 0
if __name__=='__main__': raise SystemExit(main())
