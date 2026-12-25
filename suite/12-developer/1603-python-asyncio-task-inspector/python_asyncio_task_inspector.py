import argparse, ast, json, sys
TARGETS={'create_task','ensure_future','gather','wait','wait_for','TaskGroup'}
def inspect_source(source):
    tree=ast.parse(source); hits=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Call):
            f=node.func
            name=f.attr if isinstance(f,ast.Attribute) else f.id if isinstance(f,ast.Name) else ''
            if name in TARGETS: hits.append({'line':node.lineno,'api':name})
    hits.sort(key=lambda x:(x['line'],x['api']))
    return {'asyncio_api_calls':len(hits),'calls':hits,'note':'Static inspection only; it does not prove task lifecycle correctness.'}
def main():
    p=argparse.ArgumentParser(description='Inspect Python source for asyncio task lifecycle API usage.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=inspect_source(open(a.file,encoding='utf-8').read())
    except (OSError,UnicodeError,SyntaxError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else '\n'.join(f"line {x['line']}: {x['api']}" for x in r['calls']) or 'No targeted asyncio calls found.')
    return 0
if __name__=='__main__': sys.exit(main())
