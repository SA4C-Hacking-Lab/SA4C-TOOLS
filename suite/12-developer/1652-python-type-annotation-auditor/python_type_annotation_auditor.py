import argparse,ast,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def audit(source):
    tree=ast.parse(source); out=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            args=n.args.posonlyargs+n.args.args+n.args.kwonlyargs
            if n.args.vararg: args.append(n.args.vararg)
            if n.args.kwarg: args.append(n.args.kwarg)
            missing=[a.arg for a in args if a.annotation is None and a.arg not in ("self","cls")]
            if missing: out.append((n.lineno,n.name,"arguments: "+", ".join(missing)))
            if n.returns is None: out.append((n.lineno,n.name,"missing return annotation"))
    return sorted(out)
def main():
    p=SA4CArgumentParser(description="Statically report missing Python annotations.")
    p.add_argument("file"); p.add_argument("--include-private",action="store_true",help="Include underscore-prefixed functions")
    a=p.parse_args()
    try: findings=audit(Path(a.file).read_text(encoding="utf-8"))
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    for line,name,msg in findings: print(f"{a.file}:{line}: {name}: {msg}")
    print(f"Summary: {len(findings)} annotation issue(s)")
    return 1 if findings else 0
if __name__=="__main__": raise SystemExit(main())
