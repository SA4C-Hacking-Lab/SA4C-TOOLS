# sa-apk-diff
দুই ভার্সনের APK-তে নতুন অনুমতি, ট্র্যাকার, ডোমেইন, ফাইল ও স্বাক্ষরকারীর বদল।

## ব্যবহার
    sa-apk-diff old.apk new.apk
    sa-apk-diff --all old.apk new.apk

## সীমা
- sa-apk-audit ইনস্টল থাকতে হবে, তার সীমাগুলো এখানেও প্রযোজ্য।
- বৈধ key rotation-ও স্বাক্ষরকারী বদল হিসেবে দেখাবে।

## Test
    python3 -m unittest discover -s tests -v
