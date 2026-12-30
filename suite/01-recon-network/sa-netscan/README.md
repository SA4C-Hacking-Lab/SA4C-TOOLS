# T101 — sa-netscan

নেটওয়ার্কে কোন device চালু আছে আর তাতে কোন TCP port খোলা, তা বের করার টুল।
Root বা raw socket লাগে না — শুধু সাধারণ TCP connect ব্যবহার করে, তাই
Android/Termux/non-root সব পরিবেশে চলে।

## ব্যবহার
    sa-netscan 192.168.1.1
    sa-netscan 192.168.1.0/24
    sa-netscan 192.168.1.10-192.168.1.50 -p 22,80,443
    sa-netscan 192.168.1.5 -p 1-1024 --banner
    sa-netscan 192.168.1.0/24 --open-only --json
    sa-netscan 192.168.1.0/24 --csv-out report.csv
    sa-netscan --help

## Target format
- একটা host/IP, বা কমা দিয়ে একাধিক
- CIDR: `192.168.1.0/24`
- Range: `192.168.1.1-192.168.1.50`
- একসাথে সবগুলো মিলিয়ে দেওয়া যায়: `192.168.1.5,192.168.1.0/30,10.0.0.1-10.0.0.3`

## Port format
- না দিলে ডিফল্ট ২০টা জনপ্রিয় port (21,22,80,443,3306,3389 ইত্যাদি)
- তালিকা: `22,80,443` বা রেঞ্জ: `1-1024`, দুটো মিলিয়েও দেওয়া যায়: `22,80,1000-2000`

## অপশন
    -p, --ports PORTS     কোন port scan হবে (উপরে দেখুন)
    --timeout SEC         প্রতি connect-এর সময়সীমা (default 1.0s)
    --workers N           একসাথে কত connection চেষ্টা হবে (default 100)
    --banner              খোলা port থেকে ছোট্ট banner পড়ার চেষ্টা করবে
    --json                JSON আউটপুট
    --csv-out FILE         রেজাল্ট CSV ফাইলেও লিখবে (host, alive, port, banner)
    --open-only           শুধু যে host-এ অন্তত ১টা port খোলা, সেগুলো দেখাবে

## নিরাপত্তা ও সীমা
- শুধু নিজের device থেকে plain TCP connect করে — কোনো exploit, কোনো packet
  crafting, কোনো raw socket নেই; যেকোনো অননুমোদিত নেটওয়ার্কে ব্যবহার আইনসম্মত
  নাও হতে পারে, তাই শুধু নিজের/অনুমোদিত নেটওয়ার্কে ব্যবহার করুন।
- একটা scan-এ সর্বোচ্চ ২০ লাখ (host × port) probe — এর বেশি হলে ভুল করে পুরো
  internet scan করে ফেলা আটকাতে প্রত্যাখ্যান করবে।
- CIDR/range একসাথে সর্বোচ্চ ৬৫৫৩৬টা address-এ expand হয়।
- "no response" মানে এই না যে host বন্ধ — firewall ping/connect ব্লক করতে পারে;
  তখনও port scan চলে, যদি অন্য host-এ সাড়া পাওয়া যায়।

## Install / Remove
    apt install ./sa-netscan_1.0.0_all.deb
    sa remove sa-netscan

## Test (internet লাগে না, শুধু 127.0.0.1-এ টেস্ট সার্ভার খোলে)
    python3 -m unittest discover -s tests -v
