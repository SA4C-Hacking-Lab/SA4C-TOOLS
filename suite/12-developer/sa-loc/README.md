# T090 — sa-loc
ভাষাভিত্তিক code, comment ও ফাঁকা লাইন।

## ব্যবহার
    sa-loc .
    sa-loc src --json

সব অপশন: `sa-loc --help`

## সীমা (সৎভাবে)
শুধু লাইনের শুরুর comment গোনে; docstring code হিসেবে ধরে।

## Install / Remove
    apt install ./sa-loc_1.0.0_all.deb
    sa remove sa-loc

## Test
    python3 -m unittest discover -s tests -v
