import argparse, pathlib, sys
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def inspect(text):
    issues=[]
    for n,line in enumerate(text.splitlines(),1):
        if '\t' in line[:len(line)-len(line.lstrip())]: issues.append(f"line {n}: tab indentation")
        if line.strip() and line.lstrip().startswith('-') and len(line)-len(line.lstrip()) % 2: pass
    if text.count('[')!=text.count(']'): issues.append('unbalanced square brackets (basic check)')
    if text.count('{')!=text.count('}'): issues.append('unbalanced braces (basic check)')
    return issues
def main():
    p=argparse.ArgumentParser(description='Check basic YAML formatting indicators.', epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('file',nargs='?'); p.add_argument('--strict',action='store_true',help='treat any finding as failure')
    a=p.parse_args()
    if not a.file: p.print_help(); return 0
    issues=inspect(pathlib.Path(a.file).read_text(encoding='utf-8'))
    print('YAML STRUCTURE CHECK'); print(f'File: {a.file}')
    for x in issues: print(f' - {x}')
    print(f'Findings: {len(issues)}'); print(FOOTER)
    return 1 if issues and a.strict else 0
if __name__=='__main__': sys.exit(main())
