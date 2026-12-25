# T066 — sa-path-doctor
PATH-এর সমস্যা ও একই নামের command সংঘর্ষ।

## ব্যবহার
    sa-path-doctor
    sa-path-doctor python

সব অপশন: `sa-path-doctor --help`

## সীমা (সৎভাবে)
shell alias ও function দেখতে পায় না।

## Install / Remove
    apt install ./sa-path-doctor_1.0.0_all.deb
    sa remove sa-path-doctor

## Test
    python3 -m unittest discover -s tests -v
