# T034 — sa-rename
অনেক ফাইলের নাম একসাথে বদলায়: **আগে preview দেখায়, `--apply` দিলে তবেই বদলায়, আর যেকোনো সময় undo করা যায়।**

## ব্যবহার
    sa-rename ~/photos --spaces --lower                    # শুধু দেখায়
    sa-rename ~/photos --spaces --lower --apply            # করে
    sa-rename ~/photos --undo                              # ফিরিয়ে আনে
    sa-rename . --replace "IMG_" "ছবি_" --match "*.jpg" --apply
    sa-rename . --regex "(\d+)-(\w+)" "\2_\1" --apply
    sa-rename . --number "photo_{n:03d}" --start 1 --apply
    sa-rename . -r --dirs --upper --apply                  # ভেতরের folder-সহ
    sa-rename --help

ক্রিয়াগুলো লেখার ক্রমে চলে: `--replace`, `--regex`, `--lower`, `--upper`, `--spaces`, `--prefix`, `--suffix`, `--number`। ডিফল্টে extension অপরিবর্তিত (`--full` দিলে সহ)। `.` দিয়ে শুরু নাম বাদ (`--hidden` দিলে সহ)।

## নিরাপত্তা
- **কখনো overwrite করে না:** দুটি ফাইল একই নাম পেলে, বা নতুন নামে আগে থেকে কিছু থাকলে, preview-তেই বন্ধ হয়; কিছু বদলায় না। `A.txt`/`a.txt`-কে একই ধরা হয় (অ্যান্ড্রয়েড storage case-insensitive হতে পারে)।
- নতুন নামে `/`, `..`, কন্ট্রোল অক্ষর বা ২৫৫ byte-এর বেশি হলে বাতিল; ফাইল folder-এর বাইরে যেতে পারে না।
- নাম বদলের চক্র (a→b, b→c) ও শুধু বড়-ছোট হাতের বদল দুটি ধাপে সামলায়।
- **মাঝপথে কোনো ত্রুটি বা Ctrl+C হলে নিজে সব আগের অবস্থায় ফেরায়।**
- প্রতিটি `--apply`-এ folder-এ `.sa-rename-undo-*.json` রেকর্ড থাকে। `--undo` আগে যাচাই করে (কেউ ফাইল মুছে/বদলে ফেললে সম্পূর্ণ বাতিল, আংশিক নয়), তারপর ফেরায়; রেকর্ড `.undone` হয়ে যায়।

## সীমা (সৎভাবে)
- প্রোগ্রাম হঠাৎ মেরে ফেলা হলে (কারেন্ট বন্ধ, force-stop) কিছু ফাইল `.sa-rename-tmp-*` নামে থেকে যেতে পারে; একই folder-এ `--undo` চালালে ফিরে আসে।
- পরিকল্পনা ও কাজের মাঝের মুহূর্তে অন্য কেউ গন্তব্য নামে ফাইল বানালে সেটি overwrite হয় না (থামে ও ফেরায়)।
- Folder-এর symlink অনুসরণ বা rename করে না; ফাইলের symlink নিজেই rename হয়।
- Undo রেকর্ড মুছে ফেললে undo করা যায় না।

## Install / Remove
    apt install ./sa-rename_1.0.0_all.deb
    sa remove sa-rename

## Test
    python3 -m unittest discover -s tests -v
