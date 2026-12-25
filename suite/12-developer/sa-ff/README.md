# T092 — sa-ff
তালিকা থেকে fuzzy খুঁজে বাছাই।

## ব্যবহার
    ls | sa-ff
    sa-cheats git | sa-ff -f log

সব অপশন: `sa-ff --help`

## সীমা (সৎভাবে)
লিখে Enter দিতে হয়; প্রতি অক্ষরে সরাসরি আপডেট হয় না।

## Install / Remove
    apt install ./sa-ff_1.0.0_all.deb
    sa remove sa-ff

## Test
    python3 -m unittest discover -s tests -v
