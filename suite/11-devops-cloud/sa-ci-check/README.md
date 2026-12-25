# T098 — sa-ci-check
GitHub Actions workflow-এর সাধারণ ভুল।

## ব্যবহার
    sa-ci-check
    sa-ci-check build.yml

সব অপশন: `sa-ci-check --help`

## সীমা (সৎভাবে)
text-ভিত্তিক; সব injection ধরতে পারে না।

## Install / Remove
    apt install ./sa-ci-check_1.0.0_all.deb
    sa remove sa-ci-check

## Test
    python3 -m unittest discover -s tests -v
