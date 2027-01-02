# sa-pqc
কোয়ান্টাম-দুর্বল এনক্রিপশন খোঁজা। Offline।

## ব্যবহার
    sa-pqc ~/project
    sa-pqc server.crt --json
Exit: 0 চিহ্ন নেই, 1 পাওয়া গেছে, 2 ত্রুটি

## সীমা
- PEM/SSH key, সার্টিফিকেট ও পরিচিত কোড-নাম মিলিয়ে দেখে। DER/PKCS12 ফাইল, বাইনারি ও চলমান সার্ভার পরীক্ষা করে না।
- কোড মিল মানেই ব্যবহার হচ্ছে, তা নয়; হাতে দেখে নিন।

## Test
    python3 -m unittest discover -s tests -v
