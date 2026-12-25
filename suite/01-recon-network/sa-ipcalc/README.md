# T049 — sa-ipcalc
IPv4/IPv6 subnet হিসাব, সম্পূর্ণ offline।

## ব্যবহার
    sa-ipcalc 192.168.1.10/24
    sa-ipcalc 10.0.0.0/8 --contains 10.2.3.4
    sa-ipcalc 192.168.1.0/24 --split 26

সব অপশন: `sa-ipcalc --help`

## সীমা (সৎভাবে)
split একবারে সর্বোচ্চ ১০২৪টি।

## Install / Remove
    apt install ./sa-ipcalc_1.0.0_all.deb
    sa remove sa-ipcalc

## Test
    python3 -m unittest discover -s tests -v
