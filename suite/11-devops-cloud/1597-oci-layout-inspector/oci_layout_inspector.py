import argparse,json,sys
from pathlib import Path
def inspect(root):
 r=Path(root); errors=[]; layout=r/"oci-layout"; idx=r/"index.json"
 if not layout.is_file(): errors.append("missing oci-layout")
 if not idx.is_file(): return errors+["missing index.json"]
 try: data=json.loads(idx.read_text(encoding="utf8"))
 except Exception as e: return errors+["invalid index.json: "+str(e)]
 for item in data.get("manifests",[]):
  d=item.get("digest",""); a,sep,h=d.partition(":")
  if not sep or a!="sha256" or len(h)!=64: errors.append("invalid digest: "+d)
  elif not (r/"blobs"/a/h).is_file(): errors.append("missing blob: "+d)
 return errors
def main():
 p=argparse.ArgumentParser(description="Inspect local OCI image layout files."); p.add_argument("directory"); a=p.parse_args(); e=inspect(a.directory); print(json.dumps({"ok":not e,"findings":e},indent=2)); return int(bool(e))
if __name__=="__main__": sys.exit(main())
