import argparse, json, sys
def deduplicate(sarif):
    removed=0; runs=[]
    for run in sarif.get('runs',[]):
        results=run.get('results',[]); seen=set(); kept=[]
        for item in results:
            fps=item.get('partialFingerprints') or {}
            loc=item.get('locations') or [{}]; phys=(loc[0].get('physicalLocation') or {})
            art=(phys.get('artifactLocation') or {}).get('uri',''); region=phys.get('region') or {}
            key=('fp',tuple(sorted(fps.items()))) if fps else ('loc',item.get('ruleId'),art,region.get('startLine'),item.get('message',{}).get('text',''))
            if key in seen: removed+=1
            else: seen.add(key); kept.append(item)
        run=dict(run); run['results']=kept; runs.append(run)
    result=dict(sarif); result['runs']=runs
    return {'sarif':result,'removed_count':removed,'remaining_count':sum(len(r.get('results',[])) for r in runs)}
def main():
    p=argparse.ArgumentParser(description='Deduplicate results in a local SARIF JSON report.')
    p.add_argument('input'); p.add_argument('-o','--output',required=True); a=p.parse_args()
    try:
        data=json.load(open(a.input,encoding='utf-8')); r=deduplicate(data)
        with open(a.output,'w',encoding='utf-8') as f: json.dump(r['sarif'],f,indent=2)
    except (OSError,ValueError) as e: p.error(str(e))
    print(f"Removed {r['removed_count']} duplicate finding(s); {r['remaining_count']} remain."); return 0
if __name__=='__main__': sys.exit(main())
