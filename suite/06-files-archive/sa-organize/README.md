# T075 — sa-organize
ধরন বা মাস অনুযায়ী ফাইল সাজানো, undo সহ।

## ব্যবহার
    sa-organize ~/Download
    sa-organize ~/Download --apply
    sa-organize ~/Download --undo

সব অপশন: `sa-organize --help`

## সীমা (সৎভাবে)
hard link না মানা storage (যেমন কিছু shared storage) তে সরাতে পারবে না, ত্রুটি দেবে। undo ফাইল ফেরায়, খালি হয়ে যাওয়া folder থেকে যায়।

## Install / Remove
    apt install ./sa-organize_1.0.0_all.deb
    sa remove sa-organize

## Test
    python3 -m unittest discover -s tests -v
