# T017 — sa-pycheck
Python code না চালিয়ে syntax ভুল ও কিছু সাধারণ ভুল ধরে। Offline, বাড়তি library লাগে না।

## ব্যবহার
    sa-pycheck
    sa-pycheck app.py src/
    sa-pycheck . --syntax-only
    sa-pycheck --help

- ধরে: syntax, unused-import, bare-except, mutable-default, none-compare, eval, assert-tuple, duplicate-key।
- এটি পূর্ণ linter বা type checker নয়; পরিষ্কার ফল মানে code সঠিক, তা নয়।
- যে Python দিয়ে চলছে সেই version-এর syntax ধরে পরীক্ষা করে।
- কোনো লাইন বাদ দিতে `# noqa` লিখুন।

## Install / Remove
    apt install ./sa-pycheck_1.0.0_all.deb
    sa remove sa-pycheck

## Test
    python3 -m unittest discover -s tests -v
