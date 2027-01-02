# sa-apk-audit
APK-র অনুমতি, খোলা component, ট্র্যাকার, গোপন key ও ডোমেইন রিপোর্ট। Offline।

## ব্যবহার
    sa-apk-audit app.apk
    sa-apk-audit --json app.apk

## সীমা
- static পরীক্ষা; কোড চালায় না, রিপোর্ট নিরাপত্তার নিশ্চয়তা নয়।
- ট্র্যাকার তালিকা ছোট; নাম লুকানো (obfuscated) SDK ধরা পড়বে না।
- স্বাক্ষরকারীর সার্টিফিকেট পড়ে, স্বাক্ষর যাচাই করে না (v1 স্বাক্ষর পড়ে না)।
- split APK-র প্রতিটি আলাদা দেখতে হবে।

## Test
    python3 -m unittest discover -s tests -v
