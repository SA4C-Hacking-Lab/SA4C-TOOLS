import argparse,json,sys
def matrix(rows):
 return [{"path":r.get("path",""),"methods":sorted({str(m).upper() for m in r.get("methods",[])})} for r in rows]
def main():
 p=argparse.ArgumentParser(description="Summarize declared HTTP methods by route."); p.add_argument("input"); a=p.parse_args(); print(json.dumps(matrix(json.load(open(a.input,encoding="utf8"))),indent=2)); return 0
if __name__=="__main__": sys.exit(main())
