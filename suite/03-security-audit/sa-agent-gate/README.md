# sa-agent-gate
AI এজেন্টের কমান্ডে অনুমতি ও লগ। Offline।

## ব্যবহার
    sa-agent-gate run -- git push
    sa-agent-gate check -- rm x
    sa-agent-gate -c 'ls -l'      # এজেন্টের shell হিসেবে
    sa-agent-gate stop | resume | log | log --verify
নিয়ম: ~/.sa-agent-gate/policy.json = {"allow": [regex], "deny": [regex]}

## সীমা
- **এটি sandbox নয়।** এজেন্ট গেট এড়িয়ে সরাসরি shell চালাতে পারলে আটকাবে না।
- একবার অনুমতি পাওয়া প্রোগ্রাম ভেতরে যা খুশি করতে পারে। লগের বদল ধরা পড়ে, কিন্তু শেষের লাইন বা পুরো ফাইল মুছলে ধরা পড়ে না।

## Test
    python3 -m unittest discover -s tests -v
