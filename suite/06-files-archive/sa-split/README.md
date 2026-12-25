# T074 — sa-split
বড় ফাইল ভাগ ও checksum মিলিয়ে জোড়া।

## ব্যবহার
    sa-split split big.iso -s 500 -d parts
    sa-split join parts/big.iso.parts.json

সব অপশন: `sa-split --help`

## সীমা (সৎভাবে)
checksum দুর্ঘটনাজনিত ক্ষতি ধরে; ইচ্ছাকৃত জালিয়াতির প্রমাণ নয়।

## Install / Remove
    apt install ./sa-split_1.0.0_all.deb
    sa remove sa-split

## Test
    python3 -m unittest discover -s tests -v
