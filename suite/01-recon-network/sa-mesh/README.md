# sa-mesh
ইন্টারনেট ছাড়া একই Wi-Fi/hotspot-এ এনক্রিপ্টেড (TLS 1.3) ফাইল পাঠানো।

## ব্যবহার
    sa-mesh send photo.zip                 # কোড দেখাবে
    sa-mesh recv 192.168.43.1 XXXX-XXXX-...  # অন্য ফোনে

## সীমা
- একবারে একটি ফাইল, একজন প্রাপক; ফোল্ডার আগে tar/zip করুন।
- কোড মুখে বা সামনাসামনি জানান; যে কোড জানে সে ফাইল নিতে পারে।
- দুই ফোন একই নেটওয়ার্কে থাকতে হবে; Bluetooth/Wi-Fi Direct নেই।
- Exit: 0 সফল, 2 ব্যর্থ

## Test
    python3 -m unittest discover -s tests -v
