# T041 — sa-eol
LF/CRLF ও শেষের space পরীক্ষা ও ঠিক করা; `--apply` ছাড়া কিছু বদলায় না।

## ব্যবহার
    sa-eol *.sh
    sa-eol --to lf --trim --apply script.sh

সব অপশন: `sa-eol --help`

## সীমা (সৎভাবে)
UTF-16 ফাইল binary ধরে বাদ যায়। Markdown-এর শেষের দুই space-ও `--trim` মুছে দেয়।

## Install / Remove
    apt install ./sa-eol_1.0.0_all.deb
    sa remove sa-eol

## Test
    python3 -m unittest discover -s tests -v
