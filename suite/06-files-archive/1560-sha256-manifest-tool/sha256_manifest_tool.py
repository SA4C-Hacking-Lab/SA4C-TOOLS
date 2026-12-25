import argparse,hashlib,pathlib,sys
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser(description='Create or verify a SHA-256 file manifest.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); sub=p.add_subparsers(dest='cmd',required=True)
    c=sub.add_parser('create'); c.add_argument('directory'); c.add_argument('manifest')
    v=sub.add_parser('verify'); v.add_argument('manifest'); a=p.parse_args()
    if a.cmd=='create':
        base=pathlib.Path(a.directory); rows=[]
        for f in sorted(x for x in base.rglob('*') if x.is_file() and x.resolve()!=pathlib.Path(a.manifest).resolve()): rows.append(f"{digest(f)}  {f.relative_to(base)}")
        pathlib.Path(a.manifest).write_text('\n'.join(rows)+'\n'); print(f'Created manifest: {len(rows)} file(s)')
    else:
        bad=[]
        for line in pathlib.Path(a.manifest).read_text().splitlines():
            if not line.strip(): continue
            expected,name=line.split('  ',1); f=pathlib.Path(name)
            if not f.is_file() or digest(f)!=expected: bad.append(name)
        print(f'Verification failures: {len(bad)}')
        for x in bad: print(' - '+x)
        print(FOOTER); return int(bool(bad))
    print(FOOTER); return 0
if __name__=='__main__': sys.exit(main())
