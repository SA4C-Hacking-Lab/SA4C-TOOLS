# T078 — sa-recode
encoding রূপান্তর; অক্ষর হারালে থেমে যায়।

## ব্যবহার
    sa-recode old.txt -f utf-16 -o new.txt

সব অপশন: `sa-recode --help`

## সীমা (সৎভাবে)
encoding নিজে অনুমান করে না; পুরোনো বিজয় (ANSI) বাংলা রূপান্তর করে না।

## Install / Remove
    apt install ./sa-recode_1.0.0_all.deb
    sa remove sa-recode

## Test
    python3 -m unittest discover -s tests -v
