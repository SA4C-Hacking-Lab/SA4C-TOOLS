# sa-firmware
ফার্মওয়্যার ইমেজ খুলে গোপন key, দুর্বল পাসওয়ার্ড, telnet ও পুরোনো OpenSSL খোঁজা। Offline।

## ব্যবহার
    sa-firmware router.bin

## সীমা
- gzip, xz, bzip2, lzma, zip, cpio, squashfs খোলে; JFFS2/UBIFS/এনক্রিপ্টেড ইমেজ খোলে না।
- CVE ডেটাবেস নেই; ভার্সন দেখায়, নিজে মিলিয়ে নিন।
- অজানা ইমেজ খোলার সময় sa-cage ব্যবহার করা ভালো।
- Exit: 0 উচ্চ ঝুঁকি মেলেনি, 1 মিলেছে, 2 ত্রুটি

## Test
    python3 -m unittest discover -s tests -v
