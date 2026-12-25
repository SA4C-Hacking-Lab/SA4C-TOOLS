# T032 — sa-snapdir
Folder-এর incremental backup। প্রতিটি ফাইলের বিষয়বস্তু একবারই জমা হয়, যত snapshot-ই সেটি ব্যবহার করুক। Offline।

## ব্যবহার
    sa-snapdir backup ~/project /sdcard/backups/project      # প্রথমবার পুরোটা, পরে শুধু বদলানো অংশ
    sa-snapdir list /sdcard/backups/project
    sa-snapdir show /sdcard/backups/project latest
    sa-snapdir restore /sdcard/backups/project latest ~/project-restored
    sa-snapdir restore DEST 20261218-103000 NEW --path src/main.py
    sa-snapdir verify DEST
    sa-snapdir prune DEST --keep 5           # শুধু দেখায়
    sa-snapdir prune DEST --keep 5 --yes     # পুরোনো snapshot ও অপ্রয়োজনীয় ডেটা মোছে
    sa-snapdir --help

## নিরাপত্তার নিয়ম
- **Restore কখনো কিছু overwrite করে না**: লক্ষ্য folder নতুন বা খালি হতে হবে। প্রতিটি ফাইলের hash যাচাই হয়; কিছু নষ্ট হলে থামে এবং আধখেঁচড়া folder রাখে না।
- Backup folder-এ অন্য জিনিস থাকলে সেটি ব্যবহার করে না। চলাকালে `lock` ফাইল থাকে; আগের বার মাঝপথে থেমে গেলে সেটি নিজে মুছতে হবে (বার্তায় বলে)।
- `prune` আগে কেবল দেখায়; কোনো রাখা snapshot নষ্ট থাকলে কিছুই মোছে না। কমপক্ষে ১টি রাখতেই হয়।
- Backup-এর ভেতরের পথ যাচাই হয়, তাই বিকৃত backup restore-এর সময় বাইরে লিখতে পারে না।

## সীমা (সৎভাবে)
- **দ্রুত পরীক্ষায় আকার ও পরিবর্তনের সময় মিললে ফাইল আবার পড়া হয় না।** ফাইলের বিষয়বস্তু বদলে আকার ও সময় একই রাখা হলে (অস্বাভাবিক) ধরা পড়বে না; `--verify` দিলে সব ফাইল আবার পড়া হয়।
- Symlink, device/pipe ও খালি folder সংরক্ষণ করে না (বাদ পড়াগুলো জানায়)। শুধু executable bit ও পরিবর্তনের সময় রাখে; owner/অন্য অনুমতি নয়।
- `verify` শুধু উপস্থিতি ও আকার দেখে, প্রতিটি byte নয়; প্রতিটি byte-এর যাচাই restore-এর সময় হয়।
- Backup এনক্রিপ্ট করা নয়: backup folder-এ ফাইলগুলো যেমন আছে তেমনই থাকে। গোপন ফাইল থাকলে নিরাপদ জায়গায় রাখুন।
- একই ডিভাইসে রাখা backup ডিভাইস হারালে বা নষ্ট হলে সাথে যায়; অন্য জায়গায় একটি কপি রাখুন।
- Android-এর shared storage-এ চলে (hard link ব্যবহার করে না)।

## Install / Remove
    apt install ./sa-snapdir_1.0.0_all.deb
    sa remove sa-snapdir        # backup-এর ডেটা থেকে যায়

## Test
    python3 -m unittest discover -s tests -v
