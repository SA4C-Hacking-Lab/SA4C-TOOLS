from pathlib import Path
import argparse,re
class SAHelpFormatter(argparse.HelpFormatter):
 def format_help(self):
  return super().format_help() + '\n\nThis package 📦 was created by  Liton Islam.\n👑👑👑👑SA4C👑👑👑👑👑\n🔥 Satanism Anhilation 🔥\n'
PATTERNS=[(re.compile(r'(?i)(authorization\s*:\s*bearer\s+)[A-Za-z0-9._~+/-]+=*'),r'\1[REDACTED]'),(re.compile(r'(?i)((?:api[_-]?key|token|password|secret)\s*[=:]\s*)[^\s,;]+'),r'\1[REDACTED]'),(re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'), '[EMAIL_REDACTED]')]
def redact(text,marker='[REDACTED]'):
 for pat,repl in PATTERNS:
  text=pat.sub(lambda m: (m.group(1)+marker) if m.lastindex else marker,text)
 return text
def main():
 p=argparse.ArgumentParser(formatter_class=SAHelpFormatter, description='Redact common secrets from text logs.')
 p.add_argument('input');p.add_argument('--output');p.add_argument('--marker',default='[REDACTED]');a=p.parse_args()
 result=redact(Path(a.input).read_text(errors='replace'),a.marker)
 if a.output:Path(a.output).write_text(result)
 else:print(result,end='')
if __name__=='__main__':main()
