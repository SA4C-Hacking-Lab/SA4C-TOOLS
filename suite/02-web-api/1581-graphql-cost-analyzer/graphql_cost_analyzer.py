import argparse, json, re, sys
from pathlib import Path

def analyze(query, default_cost=1, list_multiplier=10, max_depth=20):
    # Lightweight lexical estimator; ignores comments and string literals, and is not a GraphQL parser.
    clean=re.sub(r'#[^\n]*',' ',query)
    clean=re.sub(r'""".*?"""|"(?:\\\\.|[^"\\\\])*"','STR',clean,flags=re.S)
    tokens=re.findall(r'\\.{3}|[_A-Za-z][_0-9A-Za-z]*|[{}()]|\\d+',clean)
    depth=0; max_seen=0; fields=0; list_hints=0; aliases=0
    for i,t in enumerate(tokens):
        if t=='{': depth+=1; max_seen=max(max_seen,depth)
        elif t=='}': depth=max(0,depth-1)
        elif re.match(r'^[_A-Za-z]',t) and t not in {'query','mutation','subscription','fragment','on','true','false','null'} and (i+1>=len(tokens) or tokens[i+1] not in {':'}):
            fields+=1
        elif t=='[': list_hints+=1
        elif t==':' and i>0: aliases+=1
    cost=fields*default_cost + list_hints*list_multiplier
    return {'fields_estimated':fields,'list_arguments_detected':list_hints,'aliases_detected':aliases,'max_selection_depth':max_seen,'estimated_cost':cost,'depth_limit_exceeded':max_seen>max_depth,'note':'Heuristic estimate only; validate with a GraphQL parser/server for authoritative cost.'}

def main(argv=None):
 p=argparse.ArgumentParser(description='Estimate GraphQL query complexity (heuristic).',epilog='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥',formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('input'); p.add_argument('--field-cost',type=int,default=1); p.add_argument('--list-multiplier',type=int,default=10); p.add_argument('--max-depth',type=int,default=20)
 a=p.parse_args(argv)
 try: print(json.dumps(analyze(Path(a.input).read_text(),a.field_cost,a.list_multiplier,a.max_depth),indent=2)); return 0
 except OSError as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())