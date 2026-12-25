import argparse, json, sys
def summarize(document):
    if isinstance(document,list): document=document[0] if document else {}
    plan=document.get('Plan',document) if isinstance(document,dict) else {}
    nodes=[]
    def walk(n):
        if not isinstance(n,dict): return
        if 'Node Type' in n:
            nodes.append({'node_type':n.get('Node Type'),'relation':n.get('Relation Name'),'startup_cost':n.get('Startup Cost'),'total_cost':n.get('Total Cost'),'plan_rows':n.get('Plan Rows')})
        for v in n.values():
            if isinstance(v,dict): walk(v)
            elif isinstance(v,list):
                for x in v:
                    if isinstance(x,dict): walk(x)
    walk(plan)
    return {'node_count':len(nodes),'sequential_scans':sum(x['node_type']=='Seq Scan' for x in nodes),'nodes':nodes,'planning_time_ms':document.get('Planning Time') if isinstance(document,dict) else None,'execution_time_ms':document.get('Execution Time') if isinstance(document,dict) else None}
def main():
    p=argparse.ArgumentParser(description='Summarize a PostgreSQL EXPLAIN (FORMAT JSON) document.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=summarize(json.load(open(a.file,encoding='utf-8')))
    except (OSError,ValueError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else f"Plan nodes: {r['node_count']}\nSequential scans: {r['sequential_scans']}\n"+'\n'.join(f"- {n['node_type']}: {n['relation'] or '-'} (cost {n['total_cost']})" for n in r['nodes']))
    return 0
if __name__=='__main__': sys.exit(main())
