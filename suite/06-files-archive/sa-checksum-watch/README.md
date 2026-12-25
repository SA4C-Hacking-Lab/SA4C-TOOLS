# T071 — sa-checksum-watch
গুরুত্বপূর্ণ ফাইল বদলেছে কি না ধরা।

## ব্যবহার
    sa-checksum-watch init base.json ~/.ssh
    sa-checksum-watch check base.json

সব অপশন: `sa-checksum-watch --help`

## সীমা (সৎভাবে)
আক্রমণকারী baseline-ও বদলাতে পারলে ধরা পড়বে না; permission বদল দেখে না।

## Install / Remove
    apt install ./sa-checksum-watch_1.0.0_all.deb
    sa remove sa-checksum-watch

## Test
    python3 -m unittest discover -s tests -v
