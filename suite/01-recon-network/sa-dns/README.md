# T012 — sa-dns
DNS record দেখা ও তিনটি public resolver-এর উত্তর তুলনা। শুধু Python stdlib।

## ব্যবহার
    sa-dns example.com
    sa-dns example.com MX
    sa-dns 1.1.1.1
    sa-dns example.com --compare
    sa-dns example.com -s 8.8.8.8 --json
    sa-dns --help

- Type: A, AAAA, CNAME, MX, NS, TXT, SOA, PTR।
- Default resolver 1.1.1.1; system বা Private DNS setting ব্যবহার করে না। query এনক্রিপ্টেড নয়।
- DNSSEC যাচাই করে না। বড় site-এ resolver ভেদে ভিন্ন IP স্বাভাবিক।

## Install / Remove
    apt install ./sa-dns_1.0.0_all.deb
    sa remove sa-dns

## Test (internet লাগে না)
    python3 -m unittest discover -s tests -v
