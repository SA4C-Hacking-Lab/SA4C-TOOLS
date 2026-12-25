import argparse, re, sys
FOOTER="This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥"
class FooterParser(argparse.ArgumentParser):
    def format_help(self):
        rendered = super().format_help().rstrip()
        # Remove argparse's wrapped epilog if a sub-parser inherited one.
        return rendered + "\n\n" + FOOTER + "\n"
class FooterParser(argparse.ArgumentParser):
    def format_help(self):
        rendered = super().format_help().rstrip()
        # Remove argparse's wrapped epilog if a sub-parser inherited one.
        return rendered + "\n\n" + FOOTER + "\n"
RX=re.compile(r'^[v=]?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$')
def parse(v):
 m=RX.fullmatch(v.strip())
 if not m: raise ValueError(f'invalid semantic version: {v}')
 return (int(m[1]),int(m[2]),int(m[3]),m[4] or '')
def compare(a,b):
 x,y=parse(a),parse(b); ax=x[:3]; by=y[:3]
 if ax!=by: return (ax>by)-(ax<by)
 if x[3]==y[3]: return 0
 if not x[3]: return 1
 if not y[3]: return -1
 return (x[3]>y[3])-(x[3]<y[3])
def satisfies(version, constraint):
 ops={'=':0,'==':0,'>':1,'>=':2,'<':-1,'<=':-2}
 m=re.fullmatch(r'\s*(>=|<=|==|=|>|<)\s*(.+?)\s*',constraint)
 if not m: raise ValueError('constraint must use =, >, >=, <, or <=')
 c=compare(version,m[2]); return {'=':c==0,'==':c==0,'>':c>0,'>=':c>=0,'<':c<0,'<=':c<=0}[m[1]]
def main(argv=None):
 p=FooterParser(description='Compare SemVer values or test a simple constraint.'); p.add_argument('version'); p.add_argument('constraint',nargs='?'); a=p.parse_args(argv)
 try:
  if a.constraint: print(f"{a.version} {'SATISFIES' if satisfies(a.version,a.constraint) else 'DOES NOT SATISFY'} {a.constraint}")
  else: print(f'Parsed version: {parse(a.version)}')
 except ValueError as e: print(f'ERROR: {e}',file=sys.stderr); return 2
 print(FOOTER); return 0
if __name__=='__main__': raise SystemExit(main())
