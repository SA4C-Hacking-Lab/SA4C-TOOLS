import argparse, json, sys
def analyze(manifest):
    layers=manifest.get('layers',[]); rows=[]
    for i,layer in enumerate(layers):
        size=layer.get('size')
        rows.append({'index':i,'digest':layer.get('digest'),'media_type':layer.get('mediaType'),'size_bytes':size})
    known=[x['size_bytes'] for x in rows if isinstance(x['size_bytes'],int) and x['size_bytes']>=0]
    return {'layer_count':len(rows),'known_total_bytes':sum(known),'unknown_size_layers':len(rows)-len(known),'layers':rows}
def main():
    p=argparse.ArgumentParser(description='Analyze layer descriptor sizes in an OCI image manifest JSON file.')
    p.add_argument('file'); p.add_argument('--json',action='store_true'); a=p.parse_args()
    try: r=analyze(json.load(open(a.file,encoding='utf-8')))
    except (OSError,ValueError) as e: p.error(str(e))
    print(json.dumps(r,indent=2) if a.json else f"Layers: {r['layer_count']}\nTotal compressed bytes: {r['known_total_bytes']}\nUnknown sizes: {r['unknown_size_layers']}")
    return 0
if __name__=='__main__': sys.exit(main())
