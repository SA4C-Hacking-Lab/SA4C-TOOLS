import argparse,json,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def validate(data,schema,path="$"):
    errors=[]
    typ=schema.get("type")
    types={"object":dict,"array":list,"string":str,"integer":int,"number":(int,float),"boolean":bool,"null":type(None)}
    if typ in types and not isinstance(data,types[typ]): return [f"{path}: expected {typ}"]
    if isinstance(data,dict):
        for k in schema.get("required",[]):
            if k not in data: errors.append(f"{path}: missing required field {k!r}")
        props=schema.get("properties",{})
        for k,v in data.items():
            if k in props: errors.extend(validate(v,props[k],f"{path}.{k}"))
    if isinstance(data,list) and "items" in schema:
        for i,v in enumerate(data): errors.extend(validate(v,schema["items"],f"{path}[{i}]"))
    return errors
def main():
    p=SA4CArgumentParser(description="Validate required fields and basic JSON types.")
    p.add_argument("data"); p.add_argument("schema"); a=p.parse_args()
    try:
        d=json.loads(Path(a.data).read_text()); s=json.loads(Path(a.schema).read_text())
        if not isinstance(s,dict): raise ValueError("schema root must be object")
        errs=validate(d,s)
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    for e in errs: print("[FAIL] "+e)
    if not errs: print("[OK] Required fields and supported basic types pass.")
    return 1 if errs else 0
if __name__=="__main__": raise SystemExit(main())
