# T024 — sa-apk-info
APK ফাইল install বা চালানো ছাড়াই দেখায়: package, version, SDK, permission, কোন component অন্য app চালাতে পারে, native library, DEX সংখ্যা, SHA-256। Offline।

## ব্যবহার
    sa-apk-info app.apk
    sa-apk-info app.apk --json
    sa-apk-info --help

## কী নিশ্চিত, কী নয়
- **Signature যাচাই করে না।** শুধু signature ফাইল/block আছে কি না দেখায় (`NOT verified`)। যাচাইয়ের জন্য পরে আলাদা টুল (sa-apk-verify) আসবে।
- App-এর নাম resource-এ রাখা থাকলে (প্রায় সব বাস্তব app) পড়ে না; তাই label প্রায়ই "(stored as a resource)" দেখাবে।
- "Reachable" তালিকা manifest-এর `exported` ও `intent-filter` থেকে হিসাব করা; আসল Android-এর সব নিয়ম (যেমন Android 12-এর বাধ্যতামূলক `exported`) এখানে নেই।
- Permission-এর তালিকা শুধু manifest-এ ঘোষিত; runtime-এ ব্যবহারকারী অনুমতি দিয়েছে কি না জানায় না।
- Obfuscated বা ইচ্ছাকৃত বিকৃত manifest-এ ভুল তথ্য দিতে পারে; এমন হলে ত্রুটি দেখিয়ে থামে।

## যাচাই
৪টি আসল APK-র ফল `aapt dump` এর সাথে মেলানো হয়েছে (package, version, SDK, permission, component) এবং ১০,০০০ বিকৃত manifest দিয়ে fuzz পরীক্ষা হয়েছে (এই পরীক্ষা ZIP-এ নেই; আসল APK তৃতীয় পক্ষের বলে দেওয়া হয়নি)।
ZIP-এর test-গুলো নিজে বানানো binary manifest ব্যবহার করে।

## Install / Remove
    apt install ./sa-apk-info_1.0.0_all.deb
    sa remove sa-apk-info

## Test
    python3 -m unittest discover -s tests -v
