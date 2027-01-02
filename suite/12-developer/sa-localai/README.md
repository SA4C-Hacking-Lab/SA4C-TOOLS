# sa-localai
ফোনের RAM অনুযায়ী অফলাইন GGUF মডেল বাছাই ও llama.cpp দিয়ে চালানো।

## ব্যবহার
    sa-localai list                       # ~/models-এর মডেল
    sa-localai run                        # খালি RAM-এ ধরে এমন সবচেয়ে বড়টি
    sa-localai get https://.../model.gguf --sha256 HASH

## সীমা
- মডেল সঙ্গে আসে না।
- RAM-এর হিসাব আনুমানিক।
- একাধিক ভাগে ভাগ করা GGUF সমর্থিত নয়।
- আসল llama-cli-র সঙ্গে পরীক্ষা করা হয়নি।

## Test
    python3 -m unittest discover -s tests -v
