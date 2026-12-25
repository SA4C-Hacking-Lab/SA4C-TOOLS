# T081 — sa-bn-text
বাংলা Unicode normalize ও অদৃশ্য অক্ষর পরিষ্কার।

## ব্যবহার
    sa-bn-text --check file.txt
    sa-bn-text file.txt -o clean.txt

সব অপশন: `sa-bn-text --help`

## সীমা (সৎভাবে)
NFC-তে ড়/ঢ়/য় অক্ষর + নুক্তা হয়ে যায়; বিজয় (ANSI) রূপান্তর করে না; ZWJ/ZWNJ রেখে দেয়।

## Install / Remove
    apt install ./sa-bn-text_1.0.0_all.deb
    sa remove sa-bn-text

## Test
    python3 -m unittest discover -s tests -v
