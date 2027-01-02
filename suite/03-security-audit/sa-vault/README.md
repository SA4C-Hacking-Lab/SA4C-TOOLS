# sa-vault
API key ও পাসওয়ার্ড এনক্রিপ্ট (AES-256-GCM) করে রাখা। Offline।

## ব্যবহার
    sa-vault init
    sa-vault set OPENAI_API_KEY
    sa-vault run -e OPENAI_API_KEY -- python app.py
    sa-vault list | get NAME | rm NAME

## সীমা
- পাসফ্রেজ ভুলে গেলে উদ্ধার করা যায় না।
- `run`-এ দেওয়া মান ওই কমান্ড দেখতে পায়।
- `init --keystore`-এ termux-keystore (Termux:API) লাগে; SA4C-TERMINAL বা আসল ফোনে এটা পরীক্ষিত নয়। অ্যাপের ডেটা মুছলে key হারাবে।

## Test
    python3 -m unittest discover -s tests -v
