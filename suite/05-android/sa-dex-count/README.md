# T062 — sa-dex-count
APK/DEX-এর method, field ও class সংখ্যা।

## ব্যবহার
    sa-dex-count app.apk

সব অপশন: `sa-dex-count --help`

## সীমা (সৎভাবে)
DEX header-এর reference সংখ্যা; একাধিক dex-এর যোগফলে একই reference বারবার গোনা হয়।

## Install / Remove
    apt install ./sa-dex-count_1.0.0_all.deb
    sa remove sa-dex-count

## Test
    python3 -m unittest discover -s tests -v
