# sa-guard
চালানোর আগে স্ক্রিপ্ট বা .deb-এর ঝুঁকি রিপোর্ট। Offline।

## ব্যবহার
    sa-guard install.sh
    sa-guard package.deb --json
    curl -s URL | sa-guard -
Exit: 0 চিহ্ন নেই, 1 মাঝারি, 2 উচ্চ, 3 পরীক্ষা অসম্পূর্ণ

## সীমা
- নিয়ম মিলিয়ে পড়ে, চালায় না। ইচ্ছা করে লুকানো কোড বা বাইনারি ধরা নাও পড়তে পারে; পরিষ্কার ফল নিরাপত্তার প্রমাণ নয়।
- zstd দিয়ে চাপা .deb পরীক্ষা করা যায় না (তখন exit 3)।

## Test
    python3 -m unittest discover -s tests -v
