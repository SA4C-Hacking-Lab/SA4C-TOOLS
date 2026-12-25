# T072 — sa-encrypt
GnuPG (AES256) দিয়ে password-ভিত্তিক encryption।

## ব্যবহার
    sa-encrypt enc notes.txt
    sa-encrypt dec notes.txt.gpg -o notes-copy.txt

সব অপশন: `sa-encrypt --help`

## সীমা (সৎভাবে)
password হারালে ফেরত নেই; আসল ফাইল মোছে না; একবারে একটি ফাইল; hard link না মানা storage-এ output লিখতে পারবে না (home-এ কাজ করুন)।

## Install / Remove
    apt install ./sa-encrypt_1.0.0_all.deb
    sa remove sa-encrypt

## Test
    python3 -m unittest discover -s tests -v
