import argparse, json, re, sys
BLOCK=re.compile(r'upstream\s+([A-Za-z0-9_.-]+)\s*\{([^{}]*)\}',re.S)
SERVER=re.compile(r'\bserver\s+([^;\s]+)')
def audit(text):
    blocks=[]; issues=[]; names=set()
    for m in BLOCK.finditer(text):
        name=m.group(1); endpoints=SERVER.findall(m.group(2))
        if name in names: issues.append(f'duplicate upstream block: {name}')
        names.add(name)
        if not endpoints: issues.append(f'upstream {name} has no server directives')
        if len(endpoints)!=len(set(endpoints)): issues.append(f'upstream {name} has duplicate server endpoints')
        blocks.append({'name':name,'servers':endpoints,'server_count':len(endpoints)})
    return {'upstream_count':len(blocks),'upstreams':blocks,'issues':issues}
def main():
    p=argparse.ArgumentParser(description='Audit Nginx upstream blocks for empty or duplicate server entries.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=audit(open(a.file,encoding='utf-8').read())
    except (OSError,UnicodeError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else f"Upstreams: {r['upstream_count']}\nIssues: {len(r['issues'])}\n"+'\n'.join(r['issues']))
    return bool(r['issues'])
if __name__=='__main__': sys.exit(main())
