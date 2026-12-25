# T051 — sa-html-lint
HTML-এর গঠন ও সাধারণ accessibility সমস্যা।

## ব্যবহার
    sa-html-lint index.html

সব অপশন: `sa-html-lint --help`

## সীমা (সৎভাবে)
পূর্ণ W3C validator নয়; CSS/JS যাচাই করে না।

## Install / Remove
    apt install ./sa-html-lint_1.0.0_all.deb
    sa remove sa-html-lint

## Test
    python3 -m unittest discover -s tests -v
