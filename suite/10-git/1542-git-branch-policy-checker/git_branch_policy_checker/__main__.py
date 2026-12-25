import argparse,json,re,subprocess

def main():
 p=argparse.ArgumentParser(description='Read-only local Git branch naming policy checker.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('--repo',default='.',help='repository directory');p.add_argument('--pattern',default=r'^(main|master|develop|feature/[a-z0-9._-]+|fix/[a-z0-9._-]+|release/[0-9.]+)$',help='Python regular expression')
 p.add_argument('--json',action='store_true',help='emit JSON');a=p.parse_args()
 try: out=subprocess.run(['git','-C',a.repo,'for-each-ref','--format=%(refname:short)','refs/heads'],capture_output=True,text=True,check=True).stdout
 except (OSError,subprocess.CalledProcessError) as e: p.error(f'Git query failed: {e}')
 try: rx=re.compile(a.pattern)
 except re.error as e: p.error(f'invalid pattern: {e}')
 names=sorted(x for x in out.splitlines() if x); bad=[x for x in names if not rx.fullmatch(x)];r={'branches':len(names),'non_compliant':bad,'ok':not bad}
 print(json.dumps(r,indent=2) if a.json else f"Branches: {len(names)}\nNon-compliant: {', '.join(bad) or 'none'}\nResult: {'PASS' if not bad else 'REVIEW'}")
 return bool(bad)
if __name__=='__main__': raise SystemExit(main())
