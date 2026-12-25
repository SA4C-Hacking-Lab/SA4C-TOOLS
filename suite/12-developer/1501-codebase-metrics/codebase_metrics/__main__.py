"""Read-only source-tree metrics."""
from pathlib import Path
import argparse, json

EXTENSIONS = {".py":"Python", ".js":"JavaScript", ".ts":"TypeScript", ".java":"Java",
              ".kt":"Kotlin", ".go":"Go", ".rs":"Rust", ".c":"C", ".h":"C/C++ header",
              ".cpp":"C++", ".sh":"Shell", ".rb":"Ruby"}

def analyze(path):
    root = Path(path)
    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")
    result = {"files": 0, "bytes": 0, "languages": {}, "lines": {"code":0,"blank":0,"comment":0},
              "python_symbols": {"functions":0,"classes":0}}
    for f in root.rglob("*"):
        if not f.is_file() or f.is_symlink() or f.suffix.lower() not in EXTENSIONS:
            continue
        try: content = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError): continue
        result["files"] += 1
        result["bytes"] += f.stat().st_size
        lang = EXTENSIONS[f.suffix.lower()]
        result["languages"][lang] = result["languages"].get(lang, 0) + 1
        for line in content.splitlines():
            s = line.strip()
            if not s: result["lines"]["blank"] += 1
            elif s.startswith(("#","//","/*","*")): result["lines"]["comment"] += 1
            else: result["lines"]["code"] += 1
        if f.suffix.lower() == ".py":
            import ast
            try: tree = ast.parse(content)
            except SyntaxError: continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)): result["python_symbols"]["functions"] += 1
                elif isinstance(node, ast.ClassDef): result["python_symbols"]["classes"] += 1
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("path"); p.add_argument("--json", action="store_true")
    a=p.parse_args(); data=analyze(a.path)
    print(json.dumps(data, indent=2) if a.json else
          f'{data["files"]} files, {data["bytes"]} bytes; {data["lines"]["code"]} code lines, '
          f'{data["python_symbols"]["functions"]} Python functions, {data["python_symbols"]["classes"]} classes')
if __name__=="__main__": main()
