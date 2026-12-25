import argparse,json,sys
from pathlib import Path

class SA4CArgumentParser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().rstrip() + "\n\n" + 'This package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥' + "\n"
def build(items):
    groups={}
    for item in items:
        if not isinstance(item,dict) or not item.get("text"): continue
        cat=str(item.get("category","Other")).strip() or "Other"
        groups.setdefault(cat,[]).append(str(item["text"]).strip())
    return "\n".join("# "+cat+"\n"+"".join("- "+t+"\n" for t in texts) for cat,texts in groups.items())
def main():
    p=SA4CArgumentParser(description="Build Markdown release notes from JSON fragments.")
    p.add_argument("file"); p.add_argument("-o","--output",help="Output Markdown file (default stdout)"); a=p.parse_args()
    try:
        data=json.loads(Path(a.file).read_text(encoding="utf-8"))
        if not isinstance(data,list): raise ValueError("input must be a JSON array")
        result=build(data)
        if a.output: Path(a.output).write_text(result+"\n",encoding="utf-8")
        else: print(result)
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 2
    return 0
if __name__=="__main__": raise SystemExit(main())
