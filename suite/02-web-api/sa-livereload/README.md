# T050 — sa-livereload
folder serve করে; ফাইল বদলালে browser নিজে reload হয়। শুধু 127.0.0.1।

## ব্যবহার
    sa-livereload site/
    sa-livereload . -p 9000

সব অপশন: `sa-livereload --help`

## সীমা (সৎভাবে)
প্রতি সেকেন্ডে পুরো folder দেখে, তাই খুব বড় folder-এ ধীর। lock/hidden ফাইল দেওয়া হয় না।

## Install / Remove
    apt install ./sa-livereload_1.0.0_all.deb
    sa remove sa-livereload

## Test
    python3 -m unittest discover -s tests -v
