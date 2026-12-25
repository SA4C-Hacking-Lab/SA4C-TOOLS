
import argparse, ast, json
from pathlib import Path
def inventory(path):
    tree=ast.parse(Path(path).read_text(encoding="utf-8"))
    rows=[]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and not n.name.startswith("_"):
            rows.append({"kind":"class" if isinstance(n,ast.ClassDef) else "function","name":n.name,"line":n.lineno})
    return rows
def main():
    p=argparse.ArgumentParser(description="List top-level public classes and functions in a Python source file.")
    p.add_argument("file"); a=p.parse_args()
    try: rows=inventory(a.file)
    except Exception as e: p.error(str(e))
    print(json.dumps(rows,indent=2))
if __name__=="__main__": main()
