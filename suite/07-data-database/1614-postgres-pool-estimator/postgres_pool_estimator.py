import argparse,json,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def estimate(max_connections,reserved,instances,workers,pool_per_worker):
 vals=(max_connections,reserved,instances,workers,pool_per_worker)
 if any(v<0 for v in vals) or instances<1 or workers<1: raise ValueError('counts must be non-negative; instances and workers must be positive')
 available=max(0,max_connections-reserved); demand=instances*workers*pool_per_worker
 return {'server_limit':max_connections,'reserved':reserved,'available_budget':available,'application_demand':demand,'within_budget':demand<=available,'recommended_pool_per_worker':available//(instances*workers)}
def main():
 p=argparse.ArgumentParser(description='Estimate connection pool capacity; not a substitute for load testing.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--max-connections',type=int,required=True); p.add_argument('--reserved',type=int,default=5); p.add_argument('--instances',type=int,default=1); p.add_argument('--workers',type=int,default=1); p.add_argument('--pool-per-worker',type=int,required=True); a=p.parse_args()
 try: print(json.dumps(estimate(a.max_connections,a.reserved,a.instances,a.workers,a.pool_per_worker),indent=2)); return 0
 except ValueError as e: print(e,file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
