# T091 — sa-snippet
command ও snippet সংরক্ষণ, খোঁজা।

## ব্যবহার
    sa-snippet add ports 'ss -tln'
    sa-snippet list port
    sa-snippet show ports

সব অপশন: `sa-snippet --help`

## সীমা (সৎভাবে)
সাধারণ লেখা হিসেবে রাখে, password রাখবেন না; কিছু নিজে চালায় না।

## Install / Remove
    apt install ./sa-snippet_1.0.0_all.deb
    sa remove sa-snippet

## Test
    python3 -m unittest discover -s tests -v
