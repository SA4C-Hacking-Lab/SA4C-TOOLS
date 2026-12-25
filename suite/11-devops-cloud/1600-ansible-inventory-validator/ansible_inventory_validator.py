import argparse,json,sys
def validate(data):
 errors=[]
 if not isinstance(data,dict): return ["root must be object"]
 groups={k:v for k,v in data.items() if isinstance(v,dict)}
 for name,g in groups.items():
  for field in ("hosts","children"):
   value=g.get(field,[])
   if not isinstance(value,(list,dict)): errors.append(f"{name}.{field} must be list or object")
   if field=="children" and isinstance(value,list):
    for child in value:
     if child not in groups: errors.append(f"{name}: unknown child group {child}")
 return errors
def main():
 p=argparse.ArgumentParser(description="Validate JSON-form Ansible inventory structure."); p.add_argument("inventory"); a=p.parse_args(); e=validate(json.load(open(a.inventory,encoding="utf8"))); print(json.dumps({"valid":not e,"errors":e},indent=2)); return int(bool(e))
if __name__=="__main__": sys.exit(main())
