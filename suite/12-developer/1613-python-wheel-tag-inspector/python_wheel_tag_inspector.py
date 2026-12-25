import argparse,json,re,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def inspect(name):
 if not name.endswith('.whl'): raise ValueError('filename must end in .whl')
 parts=name[:-4].split('-')
 if len(parts) not in (5,6): raise ValueError('invalid wheel filename segment count')
 if len(parts)==5: dist,ver,py,abi,plat=parts; build=None
 else: dist,ver,build,py,abi,plat=parts
 return {'distribution':dist,'version':ver,'build':build,'python_tag':py,'abi_tag':abi,'platform_tag':plat}
def main():
 p=argparse.ArgumentParser(description='Parse wheel filename tags without installing it.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('wheel'); a=p.parse_args()
 try: print(json.dumps(inspect(a.wheel),indent=2)); return 0
 except ValueError as e: print(f'ERROR: {e}',file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
