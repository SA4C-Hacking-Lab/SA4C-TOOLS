from pathlib import Path
import argparse,json
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
def summarize(data):
 root=data[0]['Plan'] if isinstance(data,list) and data and 'Plan' in data[0] else data.get('Plan',data) if isinstance(data,dict) else {}
 nodes=[]
 def walk(n):
  if not isinstance(n,dict):return
  nodes.append({'type':n.get('Node Type','Unknown'),'relation':n.get('Relation Name'),'estimated_rows':n.get('Plan Rows')})
  for c in n.get('Plans',[]):walk(c)
 walk(root)
 return {'node_count':len(nodes),'sequential_scans':sum(n['type']=='Seq Scan' for n in nodes),'nodes':nodes}
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Summarize an existing PostgreSQL EXPLAIN JSON plan.')
 p.add_argument('plan');p.add_argument('--json',action='store_true');a=p.parse_args();r=summarize(json.loads(Path(a.plan).read_text()))
 print(json.dumps(r,indent=2) if a.json else f"Plan nodes: {r['node_count']}\nSequential scans: {r['sequential_scans']}\n"+'\n'.join(f"  {n['type']} {n['relation'] or ''} rows={n['estimated_rows']}" for n in r['nodes']))
if __name__=='__main__':main()
