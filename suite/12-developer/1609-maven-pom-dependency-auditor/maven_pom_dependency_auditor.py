import argparse, json, sys, xml.etree.ElementTree as ET
def audit(xml_text):
    root=ET.fromstring(xml_text); ns={'m':'http://maven.apache.org/POM/4.0.0'}
    def find(el,path): return el.find(path,ns)
    deps=find(root,'m:dependencies'); rows=[]
    if deps is not None:
        for d in deps.findall('m:dependency',ns):
            def val(k):
                x=find(d,'m:'+k); return x.text.strip() if x is not None and x.text else None
            rows.append({'group_id':val('groupId'),'artifact_id':val('artifactId'),'version':val('version'),'scope':val('scope') or 'compile'})
    counts={}
    for d in rows:
        key=(d['group_id'],d['artifact_id']); counts[key]=counts.get(key,0)+1
    return {'dependency_count':len(rows),'dependencies':rows,'missing_versions':[d for d in rows if not d['version']],'duplicate_coordinates':[list(k) for k,v in counts.items() if v>1]}
def main():
    p=argparse.ArgumentParser(description='Audit direct dependencies in a Maven pom.xml file.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=audit(open(a.file,encoding='utf-8').read())
    except (OSError,UnicodeError,ET.ParseError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else f"Dependencies: {r['dependency_count']}\nMissing versions: {len(r['missing_versions'])}\nDuplicate coordinates: {len(r['duplicate_coordinates'])}")
    return bool(r['missing_versions'] or r['duplicate_coordinates'])
if __name__=='__main__': sys.exit(main())
