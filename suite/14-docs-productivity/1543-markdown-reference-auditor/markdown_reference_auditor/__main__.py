import argparse, json, re, sys
from pathlib import Path
LABEL = re.compile(r'^\s{0,3}\[([^\]]+)\]:\s*(\S+)', re.I)
USE = re.compile(r'(?<!!)\[[^\]]+\]\[([^\]]*)\]')
def audit(text):
    definitions = {}
    duplicates = []
    for number, line in enumerate(text.splitlines(), 1):
        match = LABEL.match(line)
        if match:
            key = (match.group(1).strip() or '').casefold()
            if key in definitions: duplicates.append({'line': number, 'label': key, 'first_line': definitions[key]})
            else: definitions[key] = number
    unresolved = []
    for number, line in enumerate(text.splitlines(), 1):
        for match in USE.finditer(line):
            key = (match.group(1).strip() or line[line.find('[')+1:line.find(']')]).casefold()
            if key not in definitions: unresolved.append({'line': number, 'label': key})
    return {'definitions': len(definitions), 'duplicate_definitions': duplicates, 'unresolved_references': unresolved, 'ok': not duplicates and not unresolved}
def main(argv=None):
    p=argparse.ArgumentParser(description='Audit Markdown reference-style link definitions and uses.', epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥', formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('input', help='Markdown file'); p.add_argument('--json', action='store_true', help='emit JSON')
    a=p.parse_args(argv)
    try: result=audit(Path(a.input).read_text(encoding='utf-8'))
    except (OSError,UnicodeError) as e: print(e,file=sys.stderr); return 2
    print(json.dumps(result,indent=2) if a.json else f"Definitions: {result['definitions']}\nDuplicates: {len(result['duplicate_definitions'])}\nUnresolved references: {len(result['unresolved_references'])}")
    return 0 if result['ok'] else 1
if __name__=='__main__': raise SystemExit(main())
