# T047 — sa-tls
নিজের site-এর certificate যাচাই ও মেয়াদের বাকি দিন।

## ব্যবহার
    sa-tls example.com
    sa-tls -w 14 example.com:8443

সব অপশন: `sa-tls --help`

## সীমা (সৎভাবে)
মেয়াদোত্তীর্ণ বা অবিশ্বস্ত certificate-এ বিস্তারিত না দেখিয়ে FAILED ও কারণ দেখায়।

## Install / Remove
    apt install ./sa-tls_1.0.0_all.deb
    sa remove sa-tls

## Test
    python3 -m unittest discover -s tests -v
