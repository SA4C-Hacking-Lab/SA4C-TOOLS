"""Conservative SQL whitespace and keyword formatter."""
import argparse, re
KEYWORDS={"select","from","where","join","left","right","inner","outer","on","group by","order by","having","limit","offset","insert","into","values","update","set","delete","create","table","as","and","or"}
def format_sql(sql):
    if not isinstance(sql,str) or not sql.strip(): raise ValueError("SQL input must not be empty")
    # Quoted literals are isolated and preserved verbatim.
    tokens=re.split(r"('(?:''|[^'])*'|\"(?:\"\"|[^\"])*\")",sql)
    for i in range(0,len(tokens),2):
        s=re.sub(r"\s+"," ",tokens[i])
        for kw in sorted(KEYWORDS,key=len,reverse=True):
            s=re.sub(r"\b"+re.escape(kw)+r"\b",kw.upper(),s,flags=re.I)
        s=re.sub(r"\s*,\s*",", ",s)
        s=re.sub(r"\s*=\s*"," = ",s)
        tokens[i]=s
    return "".join(tokens).strip()
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("sql",help="SQL text"); a=p.parse_args()
    try: print(format_sql(a.sql))
    except ValueError as e: p.error(str(e))
if __name__=="__main__": main()
