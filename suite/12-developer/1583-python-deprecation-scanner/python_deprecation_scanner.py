import argparse,ast,json,sys
from pathlib import Path
DEPRECATED={('asyncore','*'):'asyncore is deprecated; migrate to asyncio or another maintained networking library.',('asynchat','*'):'asynchat is deprecated; migrate to asyncio.',('distutils','*'):'distutils is deprecated; use packaging or supported build tooling.',('imp','*'):'imp is deprecated; use importlib.'}
def scan(source):
 out=[]
 try: tree=ast.parse(source)
 except SyntaxError as e: return [{'line':e.lineno or 1,'severity':'ERROR','message':f'Syntax error: {e.msg}'}]
 for n in ast.walk(tree):
  name=None
  if isinstance(n,ast.Import): name=next((a.name for a in n.names if a.name.split('.')[0] in {k[0] for k in DEPRECATED}),None)
  elif isinstance(n,ast.ImportFrom) and n.module: name=n.module
  if name:
   root=name.split('.')[0]
   if (root,'*') in DEPRECATED: out.append({'line':n.lineno,'severity':'WARNING','module':root,'message':DEPRECATED[(root,'*')]})
 return out
def main(argv=None):
 p=argparse.ArgumentParser(description='Find selected deprecated Python APIs with AST parsing.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('input'); a=p.parse_args(argv)
 try: print(json.dumps(scan(Path(a.input).read_text()),indent=2)); return 0
 except OSError as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())