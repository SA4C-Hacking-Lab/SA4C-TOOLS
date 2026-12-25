# T033 — sa-restore-check
`sa-snapdir`-এর backup সত্যিই ঠিক আছে কি না প্রমাণ করে। Backup-এ কিছু লেখে না, বদলায় না।

## ব্যবহার
    sa-restore-check /sdcard/backups/project                 # সর্বশেষ snapshot
    sa-restore-check DEST -s all                             # সব snapshot
    sa-restore-check DEST --sample 20 --no-restore           # দ্রুত নমুনা-পরীক্ষা
    sa-restore-check DEST --against ~/project                # backup-এর পর কী বদলেছে
    sa-restore-check DEST --tmp-dir /sdcard/tmp --json
    sa-restore-check --help

## কী করে
1. **প্রতিটি সংরক্ষিত ডেটা byte-by-byte আবার পড়ে** ও hash মেলায়। `sa-snapdir verify` শুধু উপস্থিতি ও আকার দেখে; আকার ঠিক রেখে ভেতরের ডেটা নষ্ট হলে শুধু এটিই ধরে।
2. **পরীক্ষামূলক restore:** অস্থায়ী folder-এ সব ফাইল লিখে, লেখা ফাইল আবার পড়ে মেলায়, অনুমতি দেখে, তারপর মুছে দেয়। এতে ধরা পড়ে যা শুধু hash দেখে পাওয়া যায় না: এই ডিভাইসে লেখা যায় না এমন নাম, ভাঙা পথ, জায়গা কম, লেখার সময় ডিস্কের ভুল।
3. Snapshot-এর ফাইল নষ্ট বা বিপজ্জনক পথ থাকলে জানায়।

ফল: `BACKUP IS HEALTHY` (exit 0) অথবা সমস্যার তালিকা (exit 1)। চালাতে না পারলে exit 2।

## সীমা (সৎভাবে)
- **শুধু `sa-snapdir` format ১ পড়ে।** সমস্যা পেলে মেরামত করে না, শুধু বলে কী নষ্ট।
- বড় backup-এ সময় লাগে (পুরো ডেটা পড়তে হয়); `--sample` শুধু নমুনা, তাই "সব ঠিক" প্রমাণ করে না।
- পরীক্ষামূলক restore-এর জন্য snapshot-এর সমান খালি জায়গা লাগে (না থাকলে জানায়, চেষ্টা করে না)। ডিফল্টে সর্বশেষ snapshot।
- যা পড়ে তা ঠিক আছে; কিন্তু **ঠিক সময়ে ঠিক ফাইলগুলো backup হয়েছিল কি না** সে বিচার করে না। `--against` দিয়ে দেখুন কী বদলেছে বা বাদ পড়েছে (এটি শুধু তথ্য, exit বদলায় না)।
- Backup যে ডিভাইসে আছে সেটি হারালে এটি কিছু করতে পারে না; অন্য জায়গায় একটি কপি রাখুন।

## Install / Remove
    apt install ./sa-restore-check_1.0.0_all.deb
    sa remove sa-restore-check

## Test
    python3 -m unittest discover -s tests -v
