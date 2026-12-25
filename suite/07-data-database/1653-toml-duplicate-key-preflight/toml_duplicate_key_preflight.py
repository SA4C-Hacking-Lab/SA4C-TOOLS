import argparse,sys,tomllib
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def validate(path):
    with open(path,"rb") as f: return tomllib.load(f)
def main():
    p=SA4CArgumentParser(description="Validate TOML syntax and duplicate keys.")
    p.add_argument("file"); a=p.parse_args()
    try: data=validate(a.file)
    except (tomllib.TOMLDecodeError,OSError) as e: print(f"[FAIL] {e}",file=sys.stderr); return 1
    print("[OK] TOML parsed successfully.")
    print(f"Top-level keys: {len(data)}")
    return 0
if __name__=="__main__": raise SystemExit(main())
