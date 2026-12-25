# T044 — sa-bench
command-এর সময় বারবার মেপে তুলনা।

## ব্যবহার
    sa-bench 'python -c pass'
    sa-bench -n 20 'sort big.txt' 'sort -u big.txt'

সব অপশন: `sa-bench --help`

## সীমা (সৎভাবে)
output ফেলে দেওয়া হয়; phone গরম হলে ফল ওঠানামা করে।

## Install / Remove
    apt install ./sa-bench_1.0.0_all.deb
    sa remove sa-bench

## Test
    python3 -m unittest discover -s tests -v
