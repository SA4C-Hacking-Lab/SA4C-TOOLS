# T009 — sa-ports
এই device-এ কোন port শোনা হচ্ছে তা দেখায়। Read-only। বাইরের কোনো device পরীক্ষা করে না।

## ব্যবহার
    sa-ports
    sa-ports --probe 8000-8100
    sa-ports --json
    sa-ports --help

- Android 10+ সাধারণত app-কে `/proc/net` পড়তে দেয় না। তখন `--probe` ব্যবহার করুন।
- `--probe` শুধু 127.0.0.1-এ TCP connect করে; process-এর নাম, UDP বা শুধু অন্য address-এ শোনা port ধরে না।
  সংযোগ হলে সংশ্লিষ্ট server-এর log-এ তা দেখা যেতে পারে।
- Process নাম শুধু অনুমতি থাকা process-এর (সাধারণত নিজের) দেখা যায়।

## Install / Remove
    apt install ./sa-ports_1.0.0_all.deb
    sa remove sa-ports

## Test
    python3 -m unittest discover -s tests -v
