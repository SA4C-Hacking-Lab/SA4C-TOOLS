# T014 — sa-serve
কোনো folder browser-এ পরীক্ষা করার read-only static web server।

## ব্যবহার
    sa-serve                     # http://127.0.0.1:8000/
    sa-serve mysite -p 9000
    sa-serve mysite --lan
    sa-serve --help

- Default-এ শুধু এই device থেকে খোলে। `--lan` দিলে একই network-এর যে কেউ পড়তে পারে; password বা HTTPS নেই।
- `.` দিয়ে শুরু ফাইল/folder এবং folder-এর বাইরে যাওয়া symlink দেওয়া হয় না।
  অন্য নামের গোপন ফাইল আটকায় না, তাই project root serve করার আগে দেখে নিন।
- Development-এর জন্য; internet-এ public server হিসেবে ব্যবহার করবেন না।

## Install / Remove
    apt install ./sa-serve_1.0.0_all.deb
    sa remove sa-serve

## Test
    python3 -m unittest discover -s tests -v
