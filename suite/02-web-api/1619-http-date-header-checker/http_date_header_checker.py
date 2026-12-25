import argparse,email.utils,json,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def validate(value):
 try:
  dt=email.utils.parsedate_to_datetime(value)
  valid=dt is not None and email.utils.format_datetime(dt,usegmt=True)==value
 except (TypeError,ValueError,OverflowError): valid=False
 return {'valid':valid,'value':value,'expected_format':'Sun, 06 Nov 1994 08:49:37 GMT'}
def main():
 p=argparse.ArgumentParser(description='Check an HTTP-date header value.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('value'); a=p.parse_args(); r=validate(a.value); print(json.dumps(r,indent=2)); return 0 if r['valid'] else 1
if __name__=='__main__': sys.exit(main())
