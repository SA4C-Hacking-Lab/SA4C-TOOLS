# T038 — sa-toml
TOML যাচাই, JSON-এ বা JSON থেকে রূপান্তর, একটি মান পড়া। Python 3.11+ লাগে। ফাইল কখনো বদলায় না।

## ব্যবহার
    sa-toml check pyproject.toml
    sa-toml to-json config.toml
    sa-toml from-json data.json > config.toml
    sa-toml get config.toml server.ports.0
    sa-toml get config.toml 'a."x.y"'
    sa-toml --help

`check` ভুল পেলে লাইন ও কলাম বলে। `get`-এ পথ বিন্দু দিয়ে; তালিকার ঘরের জন্য সংখ্যা (`servers.1.host`); নামে বিন্দু থাকলে quote।
Exit: 0 ঠিক, 1 অবৈধ ইনপুট বা মান নেই, 2 ফাইল/ব্যবহার ত্রুটি।

## নিশ্চিত যা
- `from-json`-এর লেখা TOML ছাপার আগে **নিজেই আবার পড়ে মূল ডেটার সাথে মেলানো হয়**; না মিললে কিছুই ছাপে না।
- যা TOML-এ বলা যায় না তা পরিষ্কার ভাষায় প্রত্যাখ্যান: `null`, ওপরের স্তরে তালিকা বা সংখ্যা, একই key দুবার, `NaN`/`Infinity`, জোড়াহীন surrogate অক্ষর (বার্তায় কোথায় তা বলে)।
- কোনো key-র নাম বা লেখায় quote, `\`, newline, tab, নিয়ন্ত্রণ অক্ষর, বাংলা বা emoji থাকলেও সঠিকভাবে লেখা হয়।

## সীমা (সৎভাবে)
- **`to-json`-এ তারিখ/সময় সাধারণ লেখা হয়ে যায়**, তাই JSON থেকে ফেরত TOML-এ সেগুলো আবার তারিখ নয়, লেখা থাকবে। `nan`/`inf` JSON-এ যায় না (ত্রুটি দেয়)।
- **Comment ও সাজানোর ধরন সংরক্ষিত হয় না**; তাই কোনো কনফিগ ফাইল এভাবে আবার লেখার জন্য নয় (সেই কারণে `fmt` নেই)।
- `from-json` ফল ক্রম মেনে লেখে, তবে সবার আগে সরল মান, পরে table, পরে table-এর তালিকা (TOML-এর নিয়ম)।
- ১০ MB-এর বেশি ও অতি গভীর nesting প্রত্যাখ্যাত।

## Install / Remove
    apt install ./sa-toml_1.0.0_all.deb
    sa remove sa-toml

## Test
    python3 -m unittest discover -s tests -v
