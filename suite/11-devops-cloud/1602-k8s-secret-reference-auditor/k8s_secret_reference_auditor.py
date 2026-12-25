import argparse, json, re, sys
PATTERNS=[('secretKeyRef',re.compile(r'\bname\s*:\s*([A-Za-z0-9._-]+)')),('secretName',re.compile(r'\bsecretName\s*:\s*([A-Za-z0-9._-]+)'))]
def audit(text):
    refs=[]
    lines=text.splitlines()
    for i,line in enumerate(lines,1):
        if 'secretName' in line:
            m=re.search(r'\bsecretName\s*:\s*([A-Za-z0-9._-]+)',line)
            if m: refs.append({'line':i,'kind':'secretName','name':m.group(1)})
        if 'secretKeyRef' in line:
            candidates=[line]+lines[i:min(i+4,len(lines))]
            for candidate in candidates:
                m=re.search(r'\bname\s*:\s*([A-Za-z0-9._-]+)',candidate)
                if m:
                    refs.append({'line':i,'kind':'secretKeyRef','name':m.group(1)}); break
    # De-duplicate exact line/kind/name records while preserving order.
    unique=[]; seen=set()
    for r in refs:
        key=(r['line'],r['kind'],r['name'])
        if key not in seen: seen.add(key); unique.append(r)
    return {'reference_count':len(unique),'references':unique,'values_exposed':False}
def main():
    p=argparse.ArgumentParser(description='List Secret object references from Kubernetes YAML text; never reads Secret data.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=audit(open(a.file,encoding='utf-8').read())
    except (OSError,UnicodeError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else '\n'.join(f"line {x['line']}: {x['kind']} -> {x['name']}" for x in r['references']) or 'No Secret references found.')
    return 0
if __name__=='__main__': sys.exit(main())
