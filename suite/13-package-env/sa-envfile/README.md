# T028 — sa-envfile
`.env` ফাইল যাচাই। **কোনো মান (value) কখনো ছাপে না**, শুধু key-এর নাম ও লাইন নম্বর। Offline।

## ব্যবহার
    sa-envfile check .env
    sa-envfile check .env --example .env.example
    sa-envfile keys .env
    sa-envfile diff .env .env.production      # কোন key নেই, কোনটির মান আলাদা; মান দেখায় না
    sa-envfile mask .env > share-this.txt     # KEY=*** আকারে, অন্যকে দেখানোর জন্য
    sa-envfile --help

## কী ধরে
ভুল গঠন, বন্ধ না হওয়া quote, quote-এর পরে বাড়তি লেখা, `=`-এর চারপাশে space, একই key দুবার, BOM, CRLF, UTF-8 নয়,
শেল-এ load হলে বিপজ্জনক `$(...)`/backtick, অন্য ব্যবহারকারী পড়তে পারে এমন file mode, `.env.example`-এর সাথে মিল।
খালি মান শুধু `info` (exit বদলায় না)।

## সীমা
- `.env`-এর কোনো একক নিয়ম নেই; এটি dotenv-ধরনের সাধারণ নিয়ম ধরে। আপনার framework ভিন্ন হলে (যেমন `${VAR}` প্রসারণ) সেটি যাচাই করে না।
- মান সত্যিই গোপন বা দুর্বল কি না বিচার করে না।
- `mask` শুধু key ও "মান আছে/নেই" দেখায়; comment ফেলে দেয়, কারণ comment-এ পুরোনো গোপন মান থাকতে পারে।
- ২ MB-এর বড় ফাইল নেয় না।

## Install / Remove
    apt install ./sa-envfile_1.0.0_all.deb
    sa remove sa-envfile

## Test
    python3 -m unittest discover -s tests -v
