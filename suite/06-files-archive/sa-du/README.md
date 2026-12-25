# T004 — sa-du
কোনো folder-এর কোন জিনিস বেশি জায়গা নিচ্ছে, বড় থেকে ছোট দেখায়। Read-only, offline।

## ব্যবহার
    sa-du
    sa-du ~/storage/downloads -n 30
    sa-du . --apparent --json
    sa-du --help

- Default হলো disk usage; `--apparent` ফাইলের আকার।
- Symlink অনুসরণ করে না; hardlink প্রথম যেখানে পাওয়া যায় সেখানেই গোনা হয়।
- Exit 2 মানে কিছু পড়া যায়নি, তাই হিসাব অসম্পূর্ণ।

## Install / Remove
    apt install ./sa-du_1.0.0_all.deb
    sa remove sa-du

## Test
    python3 -m unittest discover -s tests -v
