# T080 — sa-mdview
terminal-এ Markdown আরামে পড়া।

## ব্যবহার
    sa-mdview README.md
    sa-mdview -w 60 notes.md

সব অপশন: `sa-mdview --help`

## সীমা (সৎভাবে)
সাধারণ Markdown; জটিল table বা HTML সাজায় না; বাংলার প্রস্থ গণনা আনুমানিক।

## Install / Remove
    apt install ./sa-mdview_1.0.0_all.deb
    sa remove sa-mdview

## Test
    python3 -m unittest discover -s tests -v
