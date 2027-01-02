# sa-cage
কমান্ডকে সীমিত ফাইল ও নেটওয়ার্ক অনুমতিতে চালানো। Root লাগে না।

## ব্যবহার
    sa-cage --status
    sa-cage --rw ./work -- sh work/script.sh
    sa-cage --net --ro ./src -- python src/app.py

## সীমা
- ফাইল সীমায় Landlock (কার্নেল 5.13+) লাগে; না থাকলে কমান্ড চলে না, `--no-fs-limit` দিলে শুধু নেটওয়ার্ক আটকায়।
- ডিফল্টে বর্তমান ফোল্ডার খোলা নয়; সিস্টেম ও $PREFIX পড়া যায়।
- Unix socket দিয়ে অন্য লোকাল সার্ভিসের সাহায্য নেওয়া আটকায় না। সম্পূর্ণ নিরাপদ sandbox নয়।

## Test
    python3 -m unittest discover -s tests -v
