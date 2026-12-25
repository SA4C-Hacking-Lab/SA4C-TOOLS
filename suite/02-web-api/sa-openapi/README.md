# T089 — sa-openapi
OpenAPI ফাইলের মৌলিক যাচাই ও endpoint তালিকা।

## ব্যবহার
    sa-openapi openapi.json

সব অপশন: `sa-openapi --help`

## সীমা (সৎভাবে)
পূর্ণ schema validation নয়; বাইরের ফাইলের $ref পড়ে না; YAML-এ python-yaml লাগে।

## Install / Remove
    apt install ./sa-openapi_1.0.0_all.deb
    sa remove sa-openapi

## Test
    python3 -m unittest discover -s tests -v
