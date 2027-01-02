# sa-netwatch
নিজের ফোনের কোন অ্যাপ কোন IP-তে সংযোগ করছে।

## ব্যবহার
    sa-netwatch
    sa-netwatch --watch 60 --app facebook
    sa-netwatch --source su    # অথবা --source adb

## সীমা
- Android 10+ এ root বা adb (Wireless debugging, sa install android-tools) ছাড়া তালিকা পড়া যায় না।
- প্রতি সেকেন্ডের ছবি নেয়; খুব ছোট সংযোগ ও ঠিকানাবিহীন UDP বাদ পড়ে।
- IP দেখায়, ডোমেইন নাম নয়। কিছু বন্ধ (block) করে না।

## Test
    python3 -m unittest discover -s tests -v
