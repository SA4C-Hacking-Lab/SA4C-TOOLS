# T076 — sa-bigold
বড় ও পুরোনো ফাইলের তালিকা; কিছু মোছে না।

## ব্যবহার
    sa-bigold ~ -s 100 -d 180

সব অপশন: `sa-bigold --help`

## সীমা (সৎভাবে)
শেষ পরিবর্তনের সময় দেখে, শেষ ব্যবহারের নয়।

## Install / Remove
    apt install ./sa-bigold_1.0.0_all.deb
    sa remove sa-bigold

## Test
    python3 -m unittest discover -s tests -v
