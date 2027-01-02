# sa-dryrun
ফোল্ডারের কপিতে কমান্ড চালিয়ে পরিবর্তন দেখা। Offline।

## ব্যবহার
    sa-dryrun ~/project -- sed -i s/a/b/g app.py
    sa-dryrun -- ./cleanup.sh
Exit: 0 সফল, 1 কমান্ড ব্যর্থ, 2 চালানো হয়নি, 3 আসল ফোল্ডার বদলেছে

## সীমা
- **এটি sandbox নয়।** পূর্ণ পথ, `..`, নেটওয়ার্ক ও ইনস্টলের কাজ সত্যিই ঘটে। অবিশ্বস্ত কমান্ড চালাবেন না।
- বাইরে নির্দেশ করা symlink থাকলে চালায় না। ডিফল্ট সীমা 300 MB।

## Test
    python3 -m unittest discover -s tests -v
