import argparse, json, re, sys
OP_RE = re.compile(r'\b(query|mutation|subscription)\s+([_A-Za-z][_0-9A-Za-z]*)')
def inventory(source):
    found=[{'type':m.group(1),'name':m.group(2),'offset':m.start()} for m in OP_RE.finditer(source)]
    counts={}
    for item in found: counts[item['name']]=counts.get(item['name'],0)+1
    return {'operation_count':len(found),'operations':found,'duplicate_names':sorted(k for k,v in counts.items() if v>1)}
def main():
    p=argparse.ArgumentParser(description='Inventory named GraphQL operations in a local .graphql file.')
    p.add_argument('file'); p.add_argument('--json',action='store_true',help='Emit machine-readable JSON')
    a=p.parse_args()
    try: result=inventory(open(a.file,encoding='utf-8').read())
    except (OSError,UnicodeError) as e: p.error(str(e))
    print(json.dumps(result,indent=2) if a.json else f"Operations: {result['operation_count']}\nDuplicates: {', '.join(result['duplicate_names']) or 'none'}")
    return bool(result['duplicate_names'])
if __name__=='__main__': sys.exit(main())
