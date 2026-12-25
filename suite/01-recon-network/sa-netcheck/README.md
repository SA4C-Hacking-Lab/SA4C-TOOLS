# T011 — sa-netcheck
সংযোগ কোন ধাপে আটকাচ্ছে: route → internet → DNS → server → TLS।

## ব্যবহার
    sa-netcheck
    sa-netcheck github.com
    sa-netcheck --json
    sa-netcheck --help

- Default-এ 1.1.1.1 ও example.com-এর port 443-এ সংযোগ করে; অন্য server `host`, `--ip` দিয়ে দিন।
- Proxy setting ব্যবহার করে না। কিছু network 1.1.1.1 আটকায়, তখন `internet` FAIL হলেও বাকি ধাপ পাস হতে পারে।
- DNS lookup ছাড়া প্রতিটি সংযোগের সীমা `--timeout`; একাধিক IP থাকলে বেশি সময় লাগতে পারে।

## Install / Remove
    apt install ./sa-netcheck_1.0.0_all.deb
    sa remove sa-netcheck

## Test (internet লাগে না)
    python3 -m unittest discover -s tests -v
