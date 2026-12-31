# T101 — sa-netscan

এই device যে Wi-Fi/LAN নেটওয়ার্কে আছে, সেটা বিশ্লেষণ করে: কোন কোন device কানেক্টেড, তাদের IP/MAC/ভেন্ডর কী, কোন পোর্ট খোলা, এবং রাউটার (gateway) খুঁজে বের করে তার ম্যানেজমেন্ট পোর্টগুলোও আলাদাভাবে স্ক্যান করে। শুধু নিজের local subnet-এ কাজ করে — এর বাইরে কোনো host স্ক্যান করে না, কোনো exploit বা login চেষ্টা করে না; শুধু পড়ে/স্ক্যান করে।

## ব্যবহার
    sa-netscan
    sa-netscan --json
    sa-netscan --router-only
    sa-netscan --cidr 192.168.1.0/24
    sa-netscan --ports 22,80,8000-8010
    sa-netscan --no-ping          # আগের ARP cache থেকেই device list বানায়, নতুন ping পাঠায় না
    sa-netscan --no-color         # রঙ ছাড়া plain output
    sa-netscan --help

## কী করে
1. নিজের IP ও subnet বের করে (override: `--cidr`)।
2. ডিফল্টভাবে পুরো subnet-এ ping sweep চালায় (threaded), যাতে প্রতিটা device ARP/neighbor cache-এ আসে।
3. `/proc/net/arp` (বা `ip neigh`) থেকে IP → MAC ম্যাপ পড়ে, ছোট built-in OUI টেবিল দিয়ে ভেন্ডর অনুমান করে (best-effort, সব MAC prefix চেনে না)।
4. Default gateway (`/proc/net/route` বা `ip route`) বের করে রাউটার হিসেবে চিহ্নিত করে এবং তার জন্য আলাদা, বড় port list (router/IoT-এ সাধারণত বিপজ্জনক পোর্টসহ — telnet, TR-069, UPnP ইত্যাদি) স্ক্যান করে।
5. বাকি device-গুলোর জন্য common port list TCP-connect স্ক্যান করে এবং সংক্ষিপ্ত banner পড়ার চেষ্টা করে।
6. Termux:API (ঐচ্ছিক companion app) ইনস্টল থাকলে SSID/সিগন্যাল তথ্যও দেখায়; না থাকলে চুপচাপ বাদ দেয়।
7. প্রতিটা পোর্ট/device-কে severity অনুযায়ী রঙ করে দেখায়: লাল/গাঢ় লাল = সবচেয়ে বিপজ্জনক (telnet, TR-069, backdoor-prone পোর্ট), হলুদ = মাঝারি, সবুজ = কম ঝুঁকি, সায়ান = শুধু তথ্য।

## সীমাবদ্ধতা
- ping sweep Android-এর নিজস্ব `ping` কমান্ডের উপর নির্ভর করে; কিছু ডিভাইস ICMP ping বন্ধ রাখলেও TCP পোর্ট খোলা থাকতে পারে, তখন `--no-ping` দিয়ে শুধু existing ARP cache ব্যবহার করুন অথবা device-টা একবার manually ব্যবহার করে ARP cache-এ আনুন।
- MAC/vendor lookup শুধু সীমিত কিছু পরিচিত প্রস্তুতকারকের জন্য কাজ করে; বাকিগুলোতে "Unknown" দেখাবে।
- এটা শুধু scan/read করে — কোনো device-এ লগইন, exploit বা password চেষ্টা করে না।

## Install / Remove
    apt install ./sa-netscan_2.0.0_all.deb
    sa remove sa-netscan

## Test
    python3 -m unittest discover -s tests -v
