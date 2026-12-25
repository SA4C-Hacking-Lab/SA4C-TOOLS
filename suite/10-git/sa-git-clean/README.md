# T056 — sa-git-clean
merge হওয়া local branch নিরাপদে মোছা; `--apply` ছাড়া শুধু তালিকা।

## ব্যবহার
    sa-git-clean
    sa-git-clean --base main --apply

সব অপশন: `sa-git-clean --help`

## সীমা (সৎভাবে)
remote branch ছোঁয় না; squash-merge করা branch ধরা পড়ে না।

## Install / Remove
    apt install ./sa-git-clean_1.0.0_all.deb
    sa remove sa-git-clean

## Test
    python3 -m unittest discover -s tests -v
