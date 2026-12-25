import argparse,pathlib,sys,tomllib
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def inspect(data):
    project=data.get('project',{}); findings=[]
    if not project.get('name'): findings.append('missing [project].name')
    if not project.get('version') and not project.get('dynamic'): findings.append('missing version or dynamic version declaration')
    if not project.get('description'): findings.append('missing [project].description')
    if 'build-system' not in data: findings.append('missing [build-system] table')
    return findings
def main():
    p=argparse.ArgumentParser(description='Check core pyproject.toml metadata.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file',nargs='?',default='pyproject.toml'); a=p.parse_args()
    findings=inspect(tomllib.loads(pathlib.Path(a.file).read_text())); print('PYPROJECT METADATA REPORT')
    for x in findings: print(' - '+x)
    print(f'Findings: {len(findings)}'); print(FOOTER); return int(bool(findings))
if __name__=='__main__': sys.exit(main())
