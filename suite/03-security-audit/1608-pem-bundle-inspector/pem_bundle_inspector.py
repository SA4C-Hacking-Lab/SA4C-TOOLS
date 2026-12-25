import argparse, base64, json, re, sys
BEGIN=re.compile(r'^-----BEGIN ([A-Z0-9 ][A-Z0-9 -]*)-----$'); END=re.compile(r'^-----END ([A-Z0-9 ][A-Z0-9 -]*)-----$')
def inspect(text):
    lines=text.splitlines(); blocks=[]; active=None; payload=[]; start=0; issues=[]
    for no,line in enumerate(lines,1):
        b=BEGIN.match(line.strip()); e=END.match(line.strip())
        if b:
            if active: issues.append(f'line {no}: nested BEGIN before prior END')
            active=b.group(1); payload=[]; start=no
        elif e:
            if not active: issues.append(f'line {no}: END without BEGIN')
            elif e.group(1)!=active: issues.append(f'line {no}: label mismatch ({active} vs {e.group(1)})')
            else:
                raw=''.join(x.strip() for x in payload)
                try: base64.b64decode(raw,validate=True); valid=True
                except Exception: valid=False; issues.append(f'lines {start}-{no}: invalid base64 payload')
                blocks.append({'label':active,'start_line':start,'end_line':no,'base64_valid':valid})
                active=None; payload=[]
        elif active: payload.append(line)
    if active: issues.append(f'line {start}: unterminated {active} block')
    return {'block_count':len(blocks),'blocks':blocks,'issues':issues,'private_key_contents_returned':False}
def main():
    p=argparse.ArgumentParser(description='Inspect PEM block boundaries and encoding; never prints key material.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=inspect(open(a.file,encoding='ascii').read())
    except (OSError,UnicodeError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else f"PEM blocks: {r['block_count']}\nIssues: {len(r['issues'])}\n"+'\n'.join(r['issues']))
    return bool(r['issues'])
if __name__=='__main__': sys.exit(main())
