# sa-canary
ভুয়া পাসওয়ার্ডওয়ালা ফাঁদ-ফাইল বানানো; কেউ পড়লে, বদলালে বা মুছলে সতর্কতা।

## ব্যবহার
    sa-canary plant ~/passwords.txt ~/project/.env.backup
    sa-canary watch
    sa-canary check | log | list

## সীমা
- পড়া ধরতে `watch` চালু থাকতে হবে; `check` শুধু বদল/মোছা ধরে।
- Android অন্য অ্যাপের ফাইল অ্যাক্সেস এমনিই আটকায়; এটা মূলত একই অ্যাপের ভেতরের স্ক্রিপ্ট ধরার জন্য। শেয়ার্ড স্টোরেজে ঘটনা নাও আসতে পারে।
- কে পড়েছে তা জানা যায় না। backup বা search টুলও সতর্কতা তুলবে।

## Test
    python3 -m unittest discover -s tests -v
