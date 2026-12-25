# T084 — sa-uptime
নিজের service চালু আছে কি না।

## ব্যবহার
    sa-uptime https://example.com 127.0.0.1:8000
    sa-uptime -c 0 -n 30 localhost:8000

সব অপশন: `sa-uptime --help`

## সীমা (সৎভাবে)
শুধু এই ফোন থেকে দেখা; বন্ধ থাকলে পাহারা দেয় না।

## Install / Remove
    apt install ./sa-uptime_1.0.0_all.deb
    sa remove sa-uptime

## Test
    python3 -m unittest discover -s tests -v
