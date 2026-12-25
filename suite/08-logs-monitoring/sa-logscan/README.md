# T023 — sa-logscan
বড় log থেকে error ও warning বের করে একই ধরনের বার্তা একসাথে গোনে। Read-only, offline।

## ব্যবহার
    sa-logscan app.log
    sa-logscan app.log old.log.gz -l error -n 10
    sa-logscan app.log -g database
    some-command 2>&1 | sa-logscan -
    sa-logscan --help

- সাধারণ log ও Android logcat (threadtime/brief) চিনতে পারে; অন্য format-এ কিছু বাদ পড়তে বা ভুল গোনা হতে পারে।
- Stack trace-এর সব লাইন দেখায় না; `file:line` দেখে মূল ফাইল খুলুন।
- নমুনা লাইনে গোপন তথ্য থাকতে পারে; share করার আগে দেখে নিন।

## Install / Remove
    apt install ./sa-logscan_1.0.0_all.deb
    sa remove sa-logscan

## Test
    python3 -m unittest discover -s tests -v
