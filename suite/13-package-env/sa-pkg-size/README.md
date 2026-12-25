# T064 — sa-pkg-size
installed package-এর আকার, বড় আগে।

## ব্যবহার
    sa-pkg-size
    sa-pkg-size python git

সব অপশন: `sa-pkg-size --help`

## সীমা (সৎভাবে)
dpkg-এর আনুমানিক Installed-Size; ঘরে পরে তৈরি ফাইল গোনা হয় না।

## Install / Remove
    apt install ./sa-pkg-size_1.0.0_all.deb
    sa remove sa-pkg-size

## Test
    python3 -m unittest discover -s tests -v
