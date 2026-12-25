# T077 — sa-quota
folder সীমা পেরোল কি না।

## ব্যবহার
    sa-quota ~/logs=200M ~/backup=2G

সব অপশন: `sa-quota --help`

## সীমা (সৎভাবে)
শুধু সতর্ক করে, আটকায় না।

## Install / Remove
    apt install ./sa-quota_1.0.0_all.deb
    sa remove sa-quota

## Test
    python3 -m unittest discover -s tests -v
