# T097 — sa-res-check
অব্যবহৃত Android resource খোঁজা।

## ব্যবহার
    sa-res-check app/

সব অপশন: `sa-res-check --help`

## সীমা (সৎভাবে)
getIdentifier, data binding বা অন্য module-এর ব্যবহার ধরতে পারে না; মোছার আগে যাচাই করুন।

## Install / Remove
    apt install ./sa-res-check_1.0.0_all.deb
    sa remove sa-res-check

## Test
    python3 -m unittest discover -s tests -v
