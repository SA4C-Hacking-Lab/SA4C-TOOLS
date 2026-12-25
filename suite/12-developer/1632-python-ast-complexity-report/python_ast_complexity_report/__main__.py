
import argparse, ast, json
from pathlib import Path
def analyze(path):
    tree=ast.parse(Path(path).read_text(encoding="utf-8"))
    out=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            branches=sum(isinstance(x,(ast.If,ast.For,ast.AsyncFor,ast.While,ast.Try,ast.ExceptHandler,ast.Match,ast.comprehension)) for x in ast.walk(n))
            out.append({"name":n.name,"line":n.lineno,"branch_points":branches,"parameters":len(n.args.args)})
    return out
def main():
    p=argparse.ArgumentParser(description="Estimate Python function complexity using AST branch-point counts.")
    p.add_argument("file"); p.add_argument("--json",action="store_true"); a=p.parse_args()
    try: rows=analyze(a.file)
    except Exception as e: p.error(str(e))
    print(json.dumps(rows,indent=2) if a.json else "\n".join(f"{x['name']}:{x['line']} branches={x['branch_points']}" for x in rows))
if __name__=="__main__": main()
