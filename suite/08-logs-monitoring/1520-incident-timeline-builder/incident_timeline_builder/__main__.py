import argparse,json
from datetime import datetime,timezone
from pathlib import Path
def build(events):
    if not isinstance(events,list): raise ValueError("events must be a list")
    good=[]; errors=[]
    for i,e in enumerate(events):
        try:
            ts=datetime.fromisoformat(e["timestamp"].replace("Z","+00:00"))
            if ts.tzinfo is None: ts=ts.replace(tzinfo=timezone.utc)
            good.append({"timestamp":ts.astimezone(timezone.utc).isoformat(),"description":str(e.get("description","")),"source":str(e.get("source","unspecified"))})
        except (KeyError,TypeError,ValueError,AttributeError):
            errors.append({"index":i,"error":"missing or invalid ISO-8601 timestamp"})
    good.sort(key=lambda x:x["timestamp"])
    return {"events":good,"invalid_events":errors}
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
 try: print(json.dumps(build(json.loads(Path(a.file).read_text())),indent=2))
 except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
if __name__=="__main__": main()
