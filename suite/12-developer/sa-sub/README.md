# T040 — sa-sub
অনেক ফাইলে find/replace। আগে preview দেখায়; `--apply` দিলে তবেই লেখে।

## ব্যবহার
    sa-sub old_name new_name src/
    sa-sub old new src/ --apply --backup
    sa-sub -r 'v(\d+)' 'ver\1' notes.txt

সব অপশন: `sa-sub --help`

## সীমা (সৎভাবে)
binary, non-UTF-8, ৫ MB-এর বড় ফাইল ও symlink বাদ যায়। undo নেই, তাই `--backup` বা git ব্যবহার করুন।

## Install / Remove
    apt install ./sa-sub_1.0.0_all.deb
    sa remove sa-sub

## Test
    python3 -m unittest discover -s tests -v
