# T019 — sa-shlint
sh/bash script না চালিয়ে syntax ও কিছু ঝুঁকিপূর্ণ ভুল ধরে। Offline।

## ব্যবহার
    sa-shlint
    sa-shlint install.sh scripts/
    sa-shlint --json .
    sa-shlint --help

- ধরে: syntax, crlf, no-shebang, rm-variable, pipe-to-shell, chmod-777, eval, unquoted-args, cd-unchecked।
- `no-shebang` শুধু executable ফাইলে দেখায়; source করা ফাইলে নয়।
- লাইন ধরে অনুমানভিত্তিক পরীক্ষা; জটিল quoting-এ ভুল করতে বা বাদ দিতে পারে। ShellCheck-এর বিকল্প নয়।
- `set -e` থাকলে cd-unchecked দেখায় না।

## Install / Remove
    apt install ./sa-shlint_1.0.0_all.deb
    sa remove sa-shlint

## Test
    python3 -m unittest discover -s tests -v
