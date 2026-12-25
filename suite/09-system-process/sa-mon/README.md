# T043 — sa-mon
system বা একটি process-এর CPU/memory নমুনা CSV আকারে।

## ব্যবহার
    sa-mon -c 5
    sa-mon -p 1234 -n 2 -o usage.csv

সব অপশন: `sa-mon --help`

## সীমা (সৎভাবে)
Android /proc/stat বন্ধ রাখলে system CPU `n/a` হয়; process-এর CPU এক core-এর শতাংশ।

## Install / Remove
    apt install ./sa-mon_1.0.0_all.deb
    sa remove sa-mon

## Test
    python3 -m unittest discover -s tests -v
