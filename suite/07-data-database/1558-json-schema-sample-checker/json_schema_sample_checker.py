import argparse,json,pathlib,sys
FOOTER='This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
def valid(value,schema,path='$'):
    errors=[]; typ=schema.get('type')
    types={'object':dict,'array':list,'string':str,'integer':int,'number':(int,float),'boolean':bool,'null':type(None)}
    if typ in types and not isinstance(value,types[typ]): return [f'{path}: expected {typ}']
    if isinstance(value,dict):
        for key in schema.get('required',[]):
            if key not in value: errors.append(f'{path}: missing required property {key}')
        for key,sub in schema.get('properties',{}).items():
            if key in value: errors += valid(value[key],sub,f'{path}.{key}')
        if schema.get('additionalProperties') is False:
            for key in value.keys()-schema.get('properties',{}).keys(): errors.append(f'{path}: unexpected property {key}')
    if isinstance(value,list) and 'items' in schema:
        for i,item in enumerate(value): errors += valid(item,schema['items'],f'{path}[{i}]')
    if isinstance(value,str):
        if 'minLength' in schema and len(value)<schema['minLength']: errors.append(f'{path}: shorter than minLength')
        if 'enum' in schema and value not in schema['enum']: errors.append(f'{path}: value not in enum')
    return errors
def main():
    p=argparse.ArgumentParser(description='Validate JSON against a useful JSON Schema subset.',epilog='\n'+FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('schema'); p.add_argument('sample'); a=p.parse_args()
    errs=valid(json.loads(pathlib.Path(a.sample).read_text()),json.loads(pathlib.Path(a.schema).read_text())); print('JSON SAMPLE VALIDATION')
    for e in errs: print(' - '+e)
    print('VALID' if not errs else f'INVALID: {len(errs)} issue(s)'); print(FOOTER); return int(bool(errs))
if __name__=='__main__': sys.exit(main())
