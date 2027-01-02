# sa-selftest
সব SA টুল পরীক্ষা করে ভাঙাগুলোর রিপোর্ট।

## ব্যবহার
    sa-selftest                                              # ইনস্টল করা টুল
    python suite/14-docs-productivity/sa-selftest/src/sa-selftest --suite suite

## সীমা
- ইনস্টল মোডে শুধু --help চলে কি না দেখে।
- suite মোডে টেস্ট চালায়; টেস্ট পাস মানে টুলের সব কাজ ওই ফোনে চলবে, তা নয়।
- টেস্টের ভেতরের #!/bin/sh-এর কারণেও কোনো ফোনে ব্যর্থতা দেখাতে পারে।

## Test
    python3 -m unittest discover -s tests -v
