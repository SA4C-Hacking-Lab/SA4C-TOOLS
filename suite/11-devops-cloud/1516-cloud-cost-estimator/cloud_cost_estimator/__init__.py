import argparse,json,math
from pathlib import Path
def estimate(items):
    if not isinstance(items,list): raise ValueError("items must be a list")
    lines=[]; total=0.0
    for i,item in enumerate(items):
        if not isinstance(item,dict): raise ValueError(f"item {i} must be an object")
        name=item.get("name",f"item-{i+1}"); qty=item.get("quantity"); price=item.get("unit_price")
        if any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) or x<0 for x in (qty,price)):
            raise ValueError(f"{name}: quantity and unit_price must be finite non-negative numbers")
        cost=qty*price; total+=cost
        lines.append({"name":name,"quantity":qty,"unit_price":price,"estimated_cost":round(cost,6)})
    return {"currency": "user-defined", "items":lines,"estimated_total":round(total,6),"period":"monthly (as supplied)"}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: print(json.dumps(estimate(json.loads(Path(a.file).read_text())),indent=2))
 except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
