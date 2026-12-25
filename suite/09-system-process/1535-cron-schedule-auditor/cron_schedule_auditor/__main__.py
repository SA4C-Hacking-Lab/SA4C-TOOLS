import argparse, pathlib, re
FOOTER = 'Examples:\npython -m cron_schedule_auditor "*/5 * * * *"\npython -m cron_schedule_auditor --file /etc/cron.d/example\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
RANGES=[(0,59),(0,23),(1,31),(1,12),(0,7)]
def check(expr):
    fields=expr.split(); findings=[]
    if len(fields)!=5: return ['Expected exactly five cron fields']
    for i,(field,(lo,hi)) in enumerate(zip(fields,RANGES),1):
        if not re.fullmatch(r'[0-9*/?,\-]+',field): findings.append(f'Field {i}: unsupported syntax {field!r}'); continue
        for part in field.split(','):
            base,*step=part.split('/')
            if step and (not step[0].isdigit() or int(step[0])<1): findings.append(f'Field {i}: step must be a positive integer')
            if base not in ('*','?') and not re.fullmatch(r'\d+(?:-\d+)?',base): findings.append(f'Field {i}: unsupported range {base!r}'); continue
            nums=[]
            if base not in ('*','?'):
                nums=[int(x) for x in base.split('-')]
                if any(x<lo or x>hi for x in nums): findings.append(f'Field {i}: value outside {lo}..{hi}')
                if len(nums)==2 and nums[0]>nums[1]: findings.append(f'Field {i}: descending range')
    if fields[0]=='*' and fields[1]=='*': findings.append('Runs every minute; verify this frequency is intended')
    if fields[2] not in ('*','?') and fields[4] not in ('*','?'): findings.append('Day-of-month and day-of-week are both restricted; verify cron implementation semantics')
    return findings
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Audit five-field cron schedules; does not execute commands.'); p.add_argument('expression',nargs='?'); p.add_argument('--file'); p.add_argument('--version',action='version',version='cron-schedule-auditor 0.1.0'); a=p.parse_args()
    if bool(a.expression)==bool(a.file): p.error('provide exactly one expression or --file')
    rows=[(1,a.expression)] if a.expression else [(i,s.strip()) for i,s in enumerate(pathlib.Path(a.file).read_text().splitlines(),1) if s.strip() and not s.lstrip().startswith('#')]
    bad=0
    for n,s in rows:
        f=check(s); print(f'Line {n}: {s}'); [print('  - '+x) for x in f] if f else print('  OK'); bad+=bool(f)
    return 1 if bad else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
