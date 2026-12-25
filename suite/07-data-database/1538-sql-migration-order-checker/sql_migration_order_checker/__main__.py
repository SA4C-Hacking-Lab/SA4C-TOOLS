import argparse, pathlib, re, json
FOOTER = 'Examples:\npython -m sql_migration_order_checker ./migrations\npython -m sql_migration_order_checker ./migrations --json\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
PAT=re.compile(r'^(?:V)?(\d+)[_\-].+\.sql$',re.I)
def inspect(folder):
    files=sorted(pathlib.Path(folder).glob('*.sql')); parsed=[]; unparsed=[]
    for f in files:
        m=PAT.match(f.name)
        if m: parsed.append((int(m.group(1)),f.name))
        else: unparsed.append(f.name)
    parsed.sort(); counts={}
    for n,name in parsed: counts.setdefault(n,[]).append(name)
    dup={str(k):v for k,v in counts.items() if len(v)>1}; nums=sorted(counts); gaps=[]
    if nums:
        for n in range(nums[0],nums[-1]):
            if n not in counts: gaps.append(n)
    return {'files':len(files),'recognized':len(parsed),'unrecognized':unparsed,'duplicates':dup,'gaps':gaps,'ordered':[x[1] for x in parsed]}
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Audit SQL migration version filenames; never runs SQL.'); p.add_argument('directory'); p.add_argument('--json',action='store_true'); p.add_argument('--version',action='version',version='sql-migration-order-checker 0.1.0'); a=p.parse_args(); d=inspect(a.directory)
    if a.json: print(json.dumps(d,indent=2))
    else:
        print(f"SQL migrations: {d['files']} | recognized: {d['recognized']}")
        for k in ('unrecognized','duplicates','gaps'): print(f'{k}: {d[k]}')
    return 1 if d['unrecognized'] or d['duplicates'] or d['gaps'] else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
