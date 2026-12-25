import argparse,json,re,sys
REG=re.compile(r'^(?:(?P<registry>[a-zA-Z0-9.-]+(?::[0-9]+)?)/)?(?P<path>[a-z0-9]+(?:[._-][a-z0-9]+)*(?:/[a-z0-9]+(?:[._-][a-z0-9]+)*)*)(?::(?P<tag>[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}))?(?:@sha256:(?P<digest>[a-f0-9]{64}))?$')
def lint(ref):
 m=REG.fullmatch(ref); issues=[]
 if not m: issues.append('Reference does not match the supported OCI image reference subset.')
 else:
  if not m.group('tag') and not m.group('digest'): issues.append('No tag or digest specified; implicit latest may reduce reproducibility.')
  if m.group('tag')=='latest': issues.append('Mutable latest tag; prefer an immutable digest for deployments.')
 return issues
def main(argv=None):
 p=argparse.ArgumentParser(description='Lint OCI image references.',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('reference'); a=p.parse_args(argv); issues=lint(a.reference); print(json.dumps({'valid_syntax':not any('does not match' in x for x in issues),'issues':issues},indent=2)); return 1 if issues else 0
if __name__=='__main__': raise SystemExit(main())