# T060 — sa-logrotate
নির্দিষ্ট আকার পেরোলে log ঘোরানো ও gzip; `--apply` ছাড়া শুধু preview।

## ব্যবহার
    sa-logrotate -s 512 app.log
    sa-logrotate -s 512 -k 3 --apply app.log

সব অপশন: `sa-logrotate --help`

## সীমা (সৎভাবে)
copy করে truncate করে; মাঝের মুহূর্তে লেখা লাইন হারাতে পারে।

## Install / Remove
    apt install ./sa-logrotate_1.0.0_all.deb
    sa remove sa-logrotate

## Test
    python3 -m unittest discover -s tests -v
