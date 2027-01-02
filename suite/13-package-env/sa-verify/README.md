# sa-verify
হ্যাশ, স্বাক্ষর ও প্যাকেজের উৎস যাচাই। Offline।

## ব্যবহার
    sa-verify hash file.zip SHA256
    sa-verify sums SHA256SUMS --sig SHA256SUMS.asc --key pub.asc
    sa-verify deb package.deb
Exit: 0 যাচাই হয়েছে, 1 hash মিলেছে কিন্তু স্বাক্ষর ছাড়া, 2 অমিল, 3 যাচাই করা যায়নি

## সীমা
- `deb` আপনার apt তালিকা ও বিশ্বস্ত key-র ওপর নির্ভর করে; কোন সোর্স কোড থেকে বানানো তা প্রমাণ করে না।
- স্বাক্ষর পরীক্ষায় gpgv লাগে। InRelease নেই এমন রিপোতে ফল exit 1।

## Test
    python3 -m unittest discover -s tests -v
