# T054 — sa-testrun
project ধরন বুঝে test চালানো।

## ব্যবহার
    sa-testrun -n
    sa-testrun . --type python

সব অপশন: `sa-testrun --help`

## সীমা (সৎভাবে)
project-এর নিজের code চলে, তাই অচেনা project-এ আগে `-n` দিন।

## Install / Remove
    apt install ./sa-testrun_1.0.0_all.deb
    sa remove sa-testrun

## Test
    python3 -m unittest discover -s tests -v
