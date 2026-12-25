# T031 — sa-secret-scan
যেকোনো folder-এ (Git না হলেও) ভুলে রেখে দেওয়া key, token ও password খোঁজে। শুধু পড়ে। পাওয়া মান কখনো পুরো ছাপে না।

## ব্যবহার
    sa-secret-scan
    sa-secret-scan ~/projects/app
    sa-secret-scan . --ignore '*.min.js' --json
    sa-secret-scan . --write-baseline known.json     # এখনকার ফল "জানা" হিসেবে রাখো
    sa-secret-scan . --baseline known.json           # কেবল নতুন ফল দেখাও
    sa-secret-scan --help

## কী ধরে
Private key ব্লক, AWS/GitHub/GitLab/npm/Google/Slack/Stripe/SendGrid/Telegram-এর পরিচিত ধরনের key, URL-এ থাকা password,
`password = "..."` জাতীয় লাইন, আর নাম দেখে: `id_rsa`, `.env`, `*.jks`, `*.keystore`, `.netrc` ইত্যাদি (`.env.example` নয়)।
Private key ফাইল অন্যদের পড়ার মতো খোলা থাকলে আলাদা সতর্কতা।

## Baseline
`--write-baseline` ফাইলে শুধু আঙুলের ছাপ (hash) থাকে, গোপন মান নয়। একই ফাইলে নতুন, আলাদা key এলে সেটি আবার ধরা পড়ে।

## সীমা (সৎভাবে)
- এটি পরিচিত ধরন ও সাধারণ নিয়ম ধরে; **কোনো key না পেলে নিশ্চয়তা নয় যে কিছু নেই**। নিজের তৈরি বা অচেনা ধরনের secret বাদ পড়ে।
- খুব লম্বা লাইন ৫,০০০ অক্ষরের টুকরোয় ভাগ করে দেখে।
- Binary, ২ MB-এর বড় ফাইল, symlink এবং `.git`, `node_modules`, `venv` বাদ (সংখ্যা জানায়)।
- ভুল সতর্কতা হলে লাইনে `sa-allow-secret` লিখুন বা `--ignore` ব্যবহার করুন।
- পাওয়া key শুধু মুছলেই নিরাপদ নয়; একবার ছড়ালে বা commit হলে নতুন key নিন।

## Install / Remove
    apt install ./sa-secret-scan_1.0.0_all.deb
    sa remove sa-secret-scan

## Test
    python3 -m unittest discover -s tests -v
