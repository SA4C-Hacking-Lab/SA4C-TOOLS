# T069 — sa-onchange
ফাইল বদলালে command চালানো।

## ব্যবহার
    sa-onchange src -- python build.py
    sa-onchange --initial notes.md -- cat notes.md

সব অপশন: `sa-onchange --help`

## সীমা (সৎভাবে)
polling; command চলাকালীন বদল ধরা পড়ে না।

## Install / Remove
    apt install ./sa-onchange_1.0.0_all.deb
    sa remove sa-onchange

## Test
    python3 -m unittest discover -s tests -v
