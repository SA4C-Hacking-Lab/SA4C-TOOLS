import argparse,re
from pathlib import Path
TYPE_RE=re.compile(r"\b(type|interface|enum|input|scalar|union)\s+(\w+)")
FIELD_RE=re.compile(r"(\w+)\s*(?:\([^)]*\))?\s*:")
def inspect_sdl(text):
    errors=[]; names=TYPE_RE.findall(text); seen=set()
    for kind,name in names:
        if name in seen: errors.append(f"duplicate type declaration: {name}")
        seen.add(name)
    blocks=re.findall(r"\btype\s+(\w+)\s*\{([^}]*)\}",text,re.S)
    roots={name:body for name,body in blocks}
    if "Query" not in roots: errors.append("missing Query root type")
    for name,body in blocks:
        fields=FIELD_RE.findall(body)
        if len(fields)!=len(set(fields)): errors.append(f"{name}: duplicate field declaration")
        if not fields: errors.append(f"{name}: no fields detected")
    return errors
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: e=inspect_sdl(Path(a.file).read_text())
 except OSError as x: p.error(str(x))
 print("\\n".join(e) if e else "GraphQL SDL inspection passed"); raise SystemExit(bool(e))
if __name__=="__main__": main()
