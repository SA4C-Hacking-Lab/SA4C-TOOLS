import argparse, ast, json
from pathlib import Path
def graph(root):
    root=Path(root); out={}
    for f in sorted(root.rglob("*.py")):
        try: tree=ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError,UnicodeError): continue
        deps=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): deps.extend(x.name for x in n.names)
            elif isinstance(n,ast.ImportFrom): deps.append("."*n.level+(n.module or ""))
        out[str(f.relative_to(root))]=sorted(set(deps))
    return out
def main():
    p=argparse.ArgumentParser(description="Create a static Python import graph; no modules are executed.")
    p.add_argument("directory"); a=p.parse_args()
    try: print(json.dumps(graph(a.directory),indent=2))
    except Exception as e: p.error(str(e))
if __name__=="__main__": main()
