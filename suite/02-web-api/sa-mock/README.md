# T052 — sa-mock
JSON ফাইল থেকে local mock API।

## ব্যবহার
    sa-mock api.json
    sa-mock api.json --list

সব অপশন: `sa-mock --help`

## সীমা (সৎভাবে)
উত্তর স্থির; POST-এ কিছু সংরক্ষণ হয় না।

## Install / Remove
    apt install ./sa-mock_1.0.0_all.deb
    sa remove sa-mock

## Test
    python3 -m unittest discover -s tests -v
