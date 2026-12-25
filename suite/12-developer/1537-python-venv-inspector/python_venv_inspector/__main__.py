import argparse, pathlib, sys, json
FOOTER = 'Examples:\npython -m python_venv_inspector .venv\npython -m python_venv_inspector .venv --json\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'

def inspect(path):
    p=pathlib.Path(path); cfg=p/'pyvenv.cfg'; scripts=p/('Scripts' if sys.platform=='win32' else 'bin'); py=scripts/('python.exe' if sys.platform=='win32' else 'python')
    result={'path':str(p.resolve()),'exists':p.is_dir(),'config_exists':cfg.is_file(),'interpreter_exists':py.exists(),'config':{}}
    if cfg.is_file():
        for line in cfg.read_text(errors='replace').splitlines():
            if '=' in line:
                k,v=line.split('=',1); result['config'][k.strip()]=v.strip()
    result['likely_broken']=result['exists'] and (not result['config_exists'] or not result['interpreter_exists'])
    return result
def main():
    p=argparse.ArgumentParser(epilog=FOOTER, formatter_class=argparse.RawDescriptionHelpFormatter, description='Inspect a Python venv without activating or changing it.'); p.add_argument('path',nargs='?',default='.venv'); p.add_argument('--json',action='store_true'); p.add_argument('--version',action='version',version='python-venv-inspector 0.1.0'); a=p.parse_args(); d=inspect(a.path)
    if a.json: print(json.dumps(d,indent=2))
    else:
        print(f"Environment: {d['path']}\nExists: {d['exists']}\npyvenv.cfg: {d['config_exists']}\nInterpreter: {d['interpreter_exists']}\nLikely broken: {d['likely_broken']}")
        for k,v in d['config'].items(): print(f'  {k}: {v}')
    return 1 if not d['exists'] or d['likely_broken'] else 0
FOOTER = 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥'
if __name__=='__main__': raise SystemExit(main())
