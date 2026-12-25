import argparse,hashlib,json,os,sys
FOOTER="""This package 📦 was created by  Liton Islam.
👑👑👑👑SA4C👑👑👑👑👑
🔥 Satanism Anhilation 🔥"""
def inventory(root):
 groups={}
 for base,dirs,files in os.walk(root):
  dirs.sort()
  for name in sorted(files):
   path=os.path.join(base,name)
   try:
    h=hashlib.sha256()
    with open(path,'rb') as f:
     for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    groups.setdefault(h.hexdigest(),[]).append(path)
   except OSError: continue
 return [{'sha256':k,'files':v} for k,v in sorted(groups.items()) if len(v)>1]
def main():
 p=argparse.ArgumentParser(description='Find identical file contents; no files are deleted or changed.',epilog=FOOTER,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('directory'); a=p.parse_args()
 if not os.path.isdir(a.directory): print('directory not found',file=sys.stderr); return 2
 print(json.dumps({'duplicate_groups':inventory(a.directory)},indent=2)); return 0
if __name__=='__main__': sys.exit(main())
