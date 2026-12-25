# T010 — sa-ps
Process-এর তালিকা, খোঁজা ও memory/CPU সময় অনুযায়ী সাজানো। কোনো process বন্ধ করে না। Offline।

## ব্যবহার
    sa-ps
    sa-ps python
    sa-ps -s cpu -n 10
    sa-ps --full server
    sa-ps --help

- `CPU(s)` হলো শুরু থেকে ব্যবহৃত মোট CPU সময়, বর্তমান শতাংশ নয়।
- Android-এ সাধারণত শুধু নিজের app-এর process দেখা যায়।
- Command line-এ password/token থাকতে পারে, তাই শুধু `--full` দিলে দেখায়।

## Install / Remove
    apt install ./sa-ps_1.0.0_all.deb
    sa remove sa-ps

## Test
    python3 -m unittest discover -s tests -v
