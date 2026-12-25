# T003 — sa-dupes
একই content-এর ফাইল খোঁজে (আকার, তারপর SHA-256)। কিছু বদলায় বা মোছে না। Internet লাগে না।

## ব্যবহার
    sa-dupes
    sa-dupes ~/storage/downloads -m 1048576
    sa-dupes project photos -x .git --json
    sa-dupes --help

Exit: 0 duplicate নেই, 1 আছে, 2 ভুল বা কিছু ফাইল পড়া যায়নি।
Symlink অনুসরণ করে না; hardlink একবার গোনে। `extra bytes` হলো content-এর হিসাব, disk block নয়।

## Install / Remove
    apt install ./sa-dupes_1.0.0_all.deb
    sa remove sa-dupes

## Test
    python3 -m unittest discover -s tests -v
