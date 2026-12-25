# T073 — sa-passgen
নিরাপদ random password।

## ব্যবহার
    sa-passgen
    sa-passgen -l 16 -c 5 --clear

সব অপশন: `sa-passgen --help`

## সীমা (সৎভাবে)
কোথাও সংরক্ষণ করে না; terminal history/screen-এ দেখা যায়।

## Install / Remove
    apt install ./sa-passgen_1.0.0_all.deb
    sa remove sa-passgen

## Test
    python3 -m unittest discover -s tests -v
