# T026 — sa-pkg-why
কোনো package কেন install হয়ে আছে তা বলে: আপনি নিজে চেয়েছিলেন, নাকি অন্য কোনো package-এর কারণে। apt/dpkg-ভিত্তিক সিস্টেমে (SA4C-এর native `sa`, Ubuntu/Debian/Kali) কাজ করে। কিছু বদলায় না।

## ব্যবহার
    sa-pkg-why libssl3
    sa-pkg-why python --json
    sa-pkg-why --help

## কী দেখায়
- Manual (আপনার install করা) না automatic।
- Automatic হলে কোন manual package থেকে ধাপে ধাপে এখানে পৌঁছায় (সবচেয়ে ছোট পথ; `A -> B` মানে A নির্ভর করে B-র ওপর)।
- সরাসরি কারা নির্ভর করে। `?` মানে "একাধিক বিকল্পের একটি", তাই সেটি আসলে এই package-ই লাগছে কি না নিশ্চিত নয়।
- কেউ না চাইলে "autoremove-এর প্রার্থী"।

## সীমা
- শুধু depends/pre-depends ধরে; recommends/suggests নয়।
- Alpine (`apk`) সমর্থন করে না।
- ২০,০০০ package পেরোলে অনুসন্ধান থামে (তখন জানায়)।
- Android-এ `apt-cache`/`apt-mark`-এর আউটপুট ফোনে যাচাই করা হয়নি; test নকল ও Ubuntu-র আসল apt দিয়ে।

## Install / Remove
    apt install ./sa-pkg-why_1.0.0_all.deb
    sa remove sa-pkg-why

## Test
    python3 -m unittest discover -s tests -v
