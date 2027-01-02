# sa-pqlock
ML-KEM-768 + X25519 মিশ্র পদ্ধতিতে ফাইল এনক্রিপশন (AES-256-GCM)।

## ব্যবহার
    sa-pqlock keygen me
    sa-pqlock encrypt report.pdf --to friend.pub
    sa-pqlock decrypt report.pdf.sapq --key me.key

## সীমা
- এই ফরম্যাট নিজস্ব ও স্বাধীনভাবে নিরীক্ষিত নয়; শুধু sa-pqlock দিয়েই খোলে।
- প্রেরকের পরিচয় প্রমাণ করে না; public key-র ছাপ আলাদা পথে মিলিয়ে নিন।
- key বা পাসফ্রেজ হারালে ফাইল আর খোলা যাবে না।
- ফাইলের নাম ও আনুমানিক আকার লুকায় না।

## Test
    python3 -m unittest discover -s tests -v
