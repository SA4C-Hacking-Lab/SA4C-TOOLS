# T100 — sa-docgen
Python ও shell script-এর comment থেকে Markdown documentation। script চালায় না।

## ব্যবহার
    sa-docgen tool.py
    sa-docgen *.sh -o DOCS.md
    sa-docgen --strict lib.py

সব অপশন: `sa-docgen --help`

## সীমা (সৎভাবে)
সরল shell function pattern; heredoc-এর ভেতরের function-ও ধরতে পারে। শুধু Python ও shell।

## Install / Remove
    apt install ./sa-docgen_1.0.0_all.deb
    sa remove sa-docgen

## Test
    python3 -m unittest discover -s tests -v
