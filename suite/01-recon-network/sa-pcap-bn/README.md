# sa-pcap-bn
pcap/pcapng ফাইলের বাংলা সারাংশ: কে কোথায় গেল, এনক্রিপশনহীন লগইন, port scan, ARP spoofing।

## ব্যবহার
    sa-pcap-bn capture.pcap
    sa-pcap-bn --top 20 capture.pcapng

## সীমা
- ক্যাপচার করে না; অন্য টুলে নেওয়া ফাইল পড়ে।
- TCP reassembly নেই, তাই ভাগ হওয়া SNI/HTTP বাদ পড়তে পারে।
- সতর্কতাগুলো অনুমান, প্রমাণ নয়।
- নিজের বা অনুমতি আছে এমন নেটওয়ার্কের ক্যাপচার ব্যবহার করুন।

## Test
    python3 -m unittest discover -s tests -v
