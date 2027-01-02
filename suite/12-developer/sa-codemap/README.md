# sa-codemap
কোডবেসে কোন ফাইল কোনটার ওপর নির্ভরশীল। Python, Kotlin, Java, JS/TS, C/C++।

## ব্যবহার
    sa-codemap -C project summary
    sa-codemap -C project deps MainActivity.kt
    sa-codemap -C project impact core.py
    sa-codemap -C project find ClassName
    sa-codemap -C project graph > map.mmd

## সীমা
- Python ছাড়া অন্য ভাষায় pattern মিলিয়ে অনুমান করে; কিছু সম্পর্ক বাদ বা বাড়তি আসতে পারে।
- reflection, dynamic import, path alias ধরা পড়ে না।

## Test
    python3 -m unittest discover -s tests -v
