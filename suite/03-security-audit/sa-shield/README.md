# sa-shield
নিজের ফোনের নিরাপত্তা অডিট ও ১০০-তে স্কোর। শুধু পড়ে, কিছু বদলায় না।

## ব্যবহার
    sa-shield
    sa-shield --json

## সীমা
- ইনস্টল করা অ্যাপ ও তাদের অনুমতি দেখে না (APK-র জন্য sa-apk-audit)।
- Android যা পড়তে দেয় না তা '?' থাকে।
- লুকানো root ধরতে পারে না।
- SSH key পরীক্ষায় openssh লাগে।

## Test
    python3 -m unittest discover -s tests -v
