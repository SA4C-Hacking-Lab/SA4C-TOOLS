# sa-budget
ব্যাটারি, তাপ ও ডেটার সীমা মেনে কাজ চালানো।

## ব্যবহার
    sa-budget --status
    sa-budget --min-battery 30 --max-temp 42 -- sh build.sh
    sa-budget --charging-only --max-data 200 -- sh sync.sh

## সীমা
- অনেক ফোনে ব্যাটারি/নেটওয়ার্ক তথ্য পড়া যায় না; তখন ওই সীমা দিলে কাজ চলে না।
- ডেটার হিসাব পুরো ফোনের, শুধু ওই কমান্ডের নয়; কয়েক সেকেন্ড দেরিতে ধরা পড়ে।
- থামানো অবস্থায় নেটওয়ার্ক সংযোগ টাইমআউট হতে পারে।
- interactive কমান্ডের জন্য নয়।

## Test
    python3 -m unittest discover -s tests -v
