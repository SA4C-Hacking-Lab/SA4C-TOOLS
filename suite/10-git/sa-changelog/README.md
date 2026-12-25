# T093 — sa-changelog
commit থেকে changelog খসড়া।

## ব্যবহার
    sa-changelog
    sa-changelog --since v1.0 --title 1.1.0

সব অপশন: `sa-changelog --help`

## সীমা (সৎভাবে)
commit বার্তা যেমন লেখা তেমনই; প্রকাশের আগে পড়ে নিন।

## Install / Remove
    apt install ./sa-changelog_1.0.0_all.deb
    sa remove sa-changelog

## Test
    python3 -m unittest discover -s tests -v
