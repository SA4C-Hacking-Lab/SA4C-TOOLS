import argparse,json
from pathlib import Path

def validate(data, schema, path="$"):
    errors=[]
    if not isinstance(schema,dict): return [f"{path}: schema must be an object"]
    typ=schema.get("type")
    checks={"object":dict,"array":list,"string":str,"boolean":bool,"null":type(None)}
    if typ in ("integer","number"):
        ok=isinstance(data,(int,float)) and not isinstance(data,bool) and (typ!="integer" or isinstance(data,int))
    elif typ in checks: ok=isinstance(data,checks[typ])
    else: ok=True
    if not ok: return [f"{path}: expected {typ}, got {type(data).__name__}"]
    if "enum" in schema and data not in schema["enum"]: errors.append(f"{path}: value is not in enum")
    if isinstance(data,dict):
        for key in schema.get("required",[]):
            if key not in data: errors.append(f"{path}.{key}: required property missing")
        props=schema.get("properties",{})
        for key,value in data.items():
            if key in props: errors.extend(validate(value,props[key],f"{path}.{key}"))
            elif schema.get("additionalProperties") is False: errors.append(f"{path}.{key}: additional property not allowed")
    if isinstance(data,list) and "items" in schema:
        for i,value in enumerate(data): errors.extend(validate(value,schema["items"],f"{path}[{i}]"))
    if isinstance(data,str):
        if len(data)<schema.get("minLength",0): errors.append(f"{path}: string shorter than minLength")
        if len(data)>schema.get("maxLength",float("inf")): errors.append(f"{path}: string longer than maxLength")
    if isinstance(data,(int,float)) and not isinstance(data,bool):
        if data<schema.get("minimum",-float("inf")): errors.append(f"{path}: below minimum")
        if data>schema.get("maximum",float("inf")): errors.append(f"{path}: above maximum")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("data"); p.add_argument("schema"); a=p.parse_args()
    try:
        d=json.loads(Path(a.data).read_text()); s=json.loads(Path(a.schema).read_text())
        errs=validate(d,s)
    except (OSError,json.JSONDecodeError) as e: p.error(str(e))
    print("\\n".join(errs) if errs else "JSON data conforms to supported schema subset")
    raise SystemExit(bool(errs))
if __name__=="__main__": main()
