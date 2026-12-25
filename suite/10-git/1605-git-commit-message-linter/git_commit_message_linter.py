import argparse, json, re, sys
HEADER=re.compile(r'^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([^)]+\))?(!)?: .+')
def lint(message,max_subject=72):
    lines=message.rstrip('\n').splitlines(); subject=lines[0] if lines else ''; issues=[]
    if not subject: issues.append('empty subject')
    elif not HEADER.match(subject): issues.append('subject must follow Conventional Commits format')
    if len(subject)>max_subject: issues.append(f'subject exceeds {max_subject} characters')
    if len(lines)>1 and lines[1].strip(): issues.append('blank line required between subject and body')
    return {'valid':not issues,'subject':subject,'subject_length':len(subject),'issues':issues}
def main():
    p=argparse.ArgumentParser(description='Lint a commit message using Conventional Commits conventions.')
    p.add_argument('file'); p.add_argument('--max-subject',type=int,default=72); p.add_argument('--json',action='store_true'); a=p.parse_args()
    if a.max_subject<1: p.error('--max-subject must be positive')
    try: r=lint(open(a.file,encoding='utf-8').read(),a.max_subject)
    except (OSError,UnicodeError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else ('PASS' if r['valid'] else 'FAIL')+'\n'+'\n'.join('- '+x for x in r['issues']))
    return 0 if r['valid'] else 1
if __name__=='__main__': sys.exit(main())
