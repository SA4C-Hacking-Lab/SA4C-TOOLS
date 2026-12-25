# T086 — sa-webhook
local webhook গ্রহণ ও দেখা।

## ব্যবহার
    sa-webhook
    sa-webhook -p 9000 -o hooks.jsonl

সব অপশন: `sa-webhook --help`

## সীমা (সৎভাবে)
শুধু 127.0.0.1; header-এর গোপন মান ঢাকে, কিন্তু body যেমন আছে তেমনই থাকে।

## Install / Remove
    apt install ./sa-webhook_1.0.0_all.deb
    sa remove sa-webhook

## Test
    python3 -m unittest discover -s tests -v
