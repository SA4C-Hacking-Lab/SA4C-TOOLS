import argparse,pathlib,subprocess,sys
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def find(paths,limit):
    rows=[]
    for x in paths:
        p=pathlib.Path(x)
        try: size=p.stat().st_size
        except OSError: continue
        if size>=limit: rows.append((size,str(p)))
    return sorted(rows,reverse=True)
def main():
    p=argparse.ArgumentParser(description='Find large files in a supplied local file list.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('paths',nargs='*'); p.add_argument('--from-git',action='store_true',help='read tracked paths from git ls-files'); p.add_argument('--min-bytes',type=int,default=5_000_000); a=p.parse_args()
    paths=a.paths
    if a.from_git: paths=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
    rows=find(paths,a.min_bytes); print('LARGE FILE INVENTORY')
    for size,name in rows: print(f'{size:>12} bytes  {name}')
    print(f'Files above threshold: {len(rows)}'); print(FOOTER); return 0
if __name__=='__main__': sys.exit(main())
