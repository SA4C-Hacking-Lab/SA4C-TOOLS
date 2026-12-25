# T085 — sa-linkcheck
নিজের site-এর ভাঙা link।

## ব্যবহার
    sa-linkcheck public/
    sa-linkcheck http://127.0.0.1:8000/ -m 50

সব অপশন: `sa-linkcheck --help`

## সীমা (সৎভাবে)
JavaScript-এ তৈরি link দেখে না; folder mode external link যাচাই করে না; robots.txt পড়ে না, তাই কেবল নিজের site-এ চালান।

## Install / Remove
    apt install ./sa-linkcheck_1.0.0_all.deb
    sa remove sa-linkcheck

## Test
    python3 -m unittest discover -s tests -v
