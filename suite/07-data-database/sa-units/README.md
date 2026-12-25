# T079 — sa-units
data আকার, সময় ও সংখ্যা ভিত্তি রূপান্তর।

## ব্যবহার
    sa-units size 1GiB MB
    sa-units time 5400
    sa-units base 0xff

সব অপশন: `sa-units --help`

## সীমা (সৎভাবে)
মুদ্রা বা ভৌত একক নেই।

## Install / Remove
    apt install ./sa-units_1.0.0_all.deb
    sa remove sa-units

## Test
    python3 -m unittest discover -s tests -v
