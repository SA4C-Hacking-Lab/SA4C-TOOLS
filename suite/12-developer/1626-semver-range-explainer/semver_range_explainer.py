import argparse,json,re,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def explain(expr):
 parts=[]
 for token in expr.split():
  op=next((x for x in ('>=','<=','>','<','=','^','~') if token.startswith(x)),'')
  version=token[len(op):]
  valid=bool(re.fullmatch(r'v?\d+(?:\.\d+){0,2}(?:-[0-9A-Za-z.-]+)?',version))
  meaning={'^':'compatible updates within the same major version (with special zero-major rules)','~':'patch updates within the same minor version','>=':'greater than or equal','<=':'less than or equal','>':'greater than','<':'less than','=':'exact version','':'bare version; ecosystem interpretation may vary'}.get(op,'')
  parts.append({'token':token,'operator':op or 'bare','version':version,'version_syntax_valid':valid,'meaning':meaning})
 return {'expression':expr,'terms':parts,'valid_syntax':bool(parts) and all(x['version_syntax_valid'] for x in parts)}
def main():
 ap=argparse.ArgumentParser(description='Explain common semver range syntax; does not resolve ranges.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('range'); a=ap.parse_args(); r=explain(a.range); print(json.dumps(r,indent=2)); return 0 if r['valid_syntax'] else 1
if __name__=='__main__':sys.exit(main())
