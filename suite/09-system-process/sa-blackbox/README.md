# sa-blackbox
কমান্ড ক্র্যাশ করার আগে কী ঘটেছিল তার রেকর্ড। Offline।

## ব্যবহার
    sa-blackbox run -- python train.py
    sa-blackbox last
    sa-blackbox list | clear

## সীমা
- শুধু `run` দিয়ে চালানো কমান্ড রেকর্ড হয়; nano/ssh-এর মতো interactive কমান্ডের জন্য নয়।
- গোপন তথ্য ঢাকার নিয়ম সব কিছু ধরবে না।
- Android রেকর্ডারকেও মারলে শেষ ২ সেকেন্ডের আউটপুট হারাতে পারে।

## Test
    python3 -m unittest discover -s tests -v
