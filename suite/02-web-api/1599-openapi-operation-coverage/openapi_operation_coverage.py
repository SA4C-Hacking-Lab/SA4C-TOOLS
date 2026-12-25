import argparse,json,sys
METHODS={"get","put","post","delete","options","head","patch","trace"}
def coverage(spec,inventory):
 declared={(p,m.lower()) for p,v in spec.get("paths",{}).items() if isinstance(v,dict) for m in v if m.lower() in METHODS}; actual={(x["path"],x["method"].lower()) for x in inventory}; return {"declared":len(declared),"inventory":len(actual),"missing_from_inventory":[list(x) for x in sorted(declared-actual)],"undocumented_routes":[list(x) for x in sorted(actual-declared)]}
def main():
 p=argparse.ArgumentParser(description="Compare OpenAPI JSON with route inventory JSON."); p.add_argument("spec"); p.add_argument("inventory"); a=p.parse_args(); r=coverage(json.load(open(a.spec)),json.load(open(a.inventory))); print(json.dumps(r,indent=2)); return int(bool(r["missing_from_inventory"]))
if __name__=="__main__": sys.exit(main())
