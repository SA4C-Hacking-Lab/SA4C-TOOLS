import argparse,pathlib,sys
from urllib.parse import urlsplit,urlunsplit
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def normalize(lines,sort=False):
    seen=set(); out=[]
    for raw in lines:
        value=raw.strip()
        if not value or value.startswith('#'): continue
        parts=urlsplit(value)
        if parts.scheme not in ('http','https') or not parts.netloc: continue
        normalized=urlunsplit((parts.scheme.lower(),parts.netloc.lower(),parts.path or '/',parts.query,''))
        if normalized not in seen: seen.add(normalized); out.append(normalized)
    return sorted(out) if sort else out
def main():
    p=argparse.ArgumentParser(description='Normalize and deduplicate HTTP(S) URL lists.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--sort',action='store_true'); p.add_argument('-o','--output'); a=p.parse_args()
    result=normalize(pathlib.Path(a.file).read_text().splitlines(),a.sort); output='\n'.join(result)+'\n'
    if a.output: pathlib.Path(a.output).write_text(output)
    else: print(output,end='')
    print(FOOTER,file=sys.stderr); return 0
if __name__=='__main__': sys.exit(main())
