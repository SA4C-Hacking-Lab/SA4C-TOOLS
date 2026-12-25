# T059 — sa-logtail
একাধিক log রঙসহ follow।

## ব্যবহার
    sa-logtail app.log error.log
    sa-logtail -g ERROR --no-follow app.log

সব অপশন: `sa-logtail --help`

## সীমা (সৎভাবে)
শুরুতে শেষ ১ MB থেকে লাইন নেয়; খুব দ্রুত rotate হলে কিছু লাইন বাদ যেতে পারে।

## Install / Remove
    apt install ./sa-logtail_1.0.0_all.deb
    sa remove sa-logtail

## Test
    python3 -m unittest discover -s tests -v
