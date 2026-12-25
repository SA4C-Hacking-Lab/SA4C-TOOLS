# T048 — sa-httpstat
একটি request-এর DNS, connect, TLS, অপেক্ষা ও download সময়।

## ব্যবহার
    sa-httpstat https://example.com
    sa-httpstat -I --json https://example.com

সব অপশন: `sa-httpstat --help`

## সীমা (সৎভাবে)
redirect অনুসরণ ও proxy সমর্থন করে না; প্রথম IP ব্যবহার করে; ৫০ MB-তে থামে।

## Install / Remove
    apt install ./sa-httpstat_1.0.0_all.deb
    sa remove sa-httpstat

## Test
    python3 -m unittest discover -s tests -v
