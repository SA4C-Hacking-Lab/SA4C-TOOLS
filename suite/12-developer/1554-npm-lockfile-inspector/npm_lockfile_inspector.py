import argparse,json,pathlib,sys
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def inspect(data):
    if not isinstance(data,dict): raise ValueError('lockfile root must be an object')
    packages=data.get('packages',{}); deps=data.get('dependencies',{})
    return {'lockfileVersion':data.get('lockfileVersion','unknown'),'packageEntries':len(packages),'legacyDependencies':len(deps)}
def main():
    p=argparse.ArgumentParser(description='Inspect package-lock.json without installing dependencies.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); a=p.parse_args()
    try: r=inspect(json.loads(pathlib.Path(a.file).read_text()))
    except Exception as e: print(f'Invalid lockfile: {e}',file=sys.stderr); return 2
    print('NPM LOCKFILE SUMMARY'); [print(f'{k}: {v}') for k,v in r.items()]; print(FOOTER); return 0
if __name__=='__main__': sys.exit(main())
