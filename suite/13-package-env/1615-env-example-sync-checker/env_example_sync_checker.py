import argparse,json,re,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def keys(text):
 out=set()
 for line in text.splitlines():
  s=line.strip()
  if not s or s.startswith('#') or '=' not in s: continue
  k=s.split('=',1)[0].strip()
  if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',k): out.add(k)
 return out
def compare(actual,example):
 a,e=keys(actual),keys(example); return {'missing_from_example':sorted(a-e),'unused_in_actual':sorted(e-a),'synchronized':a==e}
def main():
 p=argparse.ArgumentParser(description='Compare environment variable names only; values are never displayed.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('actual'); p.add_argument('example'); a=p.parse_args()
 try: r=compare(open(a.actual,encoding='utf-8').read(),open(a.example,encoding='utf-8').read())
 except (OSError,UnicodeError) as e: print(e,file=sys.stderr); return 2
 print(json.dumps(r,indent=2)); return 0 if r['synchronized'] else 1
if __name__=='__main__': sys.exit(main())
