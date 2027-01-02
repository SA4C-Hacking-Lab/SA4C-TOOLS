# sa-undo
ঝুঁকিপূর্ণ কমান্ডের আগে স্ন্যাপশট, পরে ফেরত। Offline।

## ব্যবহার
    sa-undo run ~/project -- rm -r build      # আগে স্ন্যাপশট, তারপর কমান্ড
    sa-undo save ~/project -m "আপডেটের আগে"
    sa-undo list
    sa-undo diff                              # শেষ স্ন্যাপশটের পর কী বদলেছে
    sa-undo restore                           # শুধু দেখায়
    sa-undo restore --yes                     # ফেরায়
    sa-undo restore ID --yes --remove-new     # পরে তৈরি ফাইলও মোছে
    sa-undo prune --keep 5

## সীমা
- কেবল দেওয়া ফোল্ডারের ভেতরের ফাইল ফেরে; প্যাকেজ, নেটওয়ার্ক বা ফোল্ডারের বাইরের পরিবর্তন ফেরে না।
- কমান্ড নিজে কী করবে তা আটকায় না। ডিফল্ট সীমা 500 MB। স্ন্যাপশট এনক্রিপ্ট করা নয়।

## Test
    python3 -m unittest discover -s tests -v
