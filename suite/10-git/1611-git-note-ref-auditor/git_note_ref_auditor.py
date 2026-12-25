import argparse,json,subprocess,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def inventory(repo='.'):
 p=subprocess.run(['git','-C',repo,'for-each-ref','--format=%(refname) %(objectname)','refs/notes'],capture_output=True,text=True)
 if p.returncode: raise RuntimeError(p.stderr.strip() or 'git ref query failed')
 return [{'ref':line.split()[0],'object':line.split()[1]} for line in p.stdout.splitlines() if len(line.split())==2]
def main():
 a=argparse.ArgumentParser(description='List Git notes refs; read-only.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--repo',default='.'); a.add_argument('--json',action='store_true'); x=a.parse_args()
 try: rows=inventory(x.repo)
 except (RuntimeError,OSError) as e: print(f'ERROR: {e}',file=sys.stderr); return 2
 print(json.dumps(rows,indent=2) if x.json else ('No notes refs found.' if not rows else '\n'.join(f"{r['ref']} {r['object']}" for r in rows))); return 0
if __name__=='__main__': sys.exit(main())
