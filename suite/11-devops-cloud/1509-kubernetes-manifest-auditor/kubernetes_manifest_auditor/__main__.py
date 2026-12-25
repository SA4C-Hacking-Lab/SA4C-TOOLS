"""Static checks for JSON Kubernetes workload manifests (YAML parsing is intentionally out of scope)."""
import argparse,json
from pathlib import Path
WORKLOADS={"Pod","Deployment","StatefulSet","DaemonSet","Job","CronJob"}
def audit(doc):
    if not isinstance(doc,dict): raise ValueError("manifest must be a JSON object")
    kind=doc.get("kind"); spec=doc.get("spec",{})
    if kind not in WORKLOADS: return [{"rule":"unsupported-kind","severity":"info","message":f"Kind {kind!r} is not inspected by this version."}]
    if kind=="Pod": pod=spec
    elif kind=="CronJob": pod=spec.get("jobTemplate",{}).get("spec",{}).get("template",{}).get("spec",{})
    else: pod=spec.get("template",{}).get("spec",{})
    if not isinstance(pod,dict): raise ValueError("workload pod spec is malformed")
    findings=[]
    def add(rule,severity,msg): findings.append({"rule":rule,"severity":severity,"message":msg})
    if pod.get("hostNetwork"): add("host-network","high","hostNetwork is enabled.")
    if pod.get("hostPID") or pod.get("hostIPC"): add("host-namespace","high","Host PID or IPC namespace is shared.")
    for c in pod.get("containers",[])+pod.get("initContainers",[]):
        name=c.get("name","unnamed"); sec=c.get("securityContext",{})
        if sec.get("privileged"): add("privileged-container","critical",f"{name} runs privileged.")
        if sec.get("runAsUser")==0: add("root-container","high",f"{name} explicitly runs as UID 0.")
        if not c.get("resources",{}).get("limits"): add("missing-resource-limits","medium",f"{name} has no resource limits.")
    for v in pod.get("volumes",[]):
        if "hostPath" in v: add("host-path-volume","high",f"Volume {v.get('name','unnamed')} mounts a host path.")
    return findings
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("file"); a=p.parse_args()
    try: docs=json.loads(Path(a.file).read_text()); docs=docs if isinstance(docs,list) else [docs]; result=[{"index":i, "findings":audit(x)} for i,x in enumerate(docs)]
    except (OSError,json.JSONDecodeError,ValueError) as e: p.error(str(e))
    print(json.dumps(result,indent=2)); raise SystemExit(1 if any(x["findings"] for x in result) else 0)
if __name__=="__main__": main()
