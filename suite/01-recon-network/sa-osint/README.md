# T102 — sa-osint

একটা ইমেইল ঠিকানার public-source OSINT recon: mail-security posture (SPF/DMARC/MX), GitHub commit-email link, একাধিক সাইটে username reuse, এবং (API key দিলে) একাধিক breach-database provider-এ check — সব একটা evidence tree আকারে, severity অনুযায়ী রঙ করে দেখানো হয়।

## ব্যবহার
    sa-osint someone@example.com
    sa-osint someone@example.com --json
    sa-osint someone@example.com --hibp-key XXXX
    sa-osint someone@example.com --hibp-key XXXX --leakcheck-key YYYY
    sa-osint someone@example.com --sites github,gitlab,reddit,keybase
    sa-osint someone@example.com --no-color
    sa-osint someone@example.com --help

## Breach check — একাধিক provider
আগে শুধু HaveIBeenPwned (API key লাগত) চেক হতো; এখন নিচের provider-গুলো সব একসাথে try হয় — প্রতিটার নিজস্ব API key লাগে, key না দিলে সেই provider-এর জন্য শুধু "skipped: no API key configured" দেখায়, কোনো error দেয় না:

| Provider | Flag |
|---|---|
| HaveIBeenPwned | `--hibp-key` |
| LeakCheck | `--leakcheck-key` |
| DeHashed | `--dehashed-key` + `--dehashed-user` |
| IntelligenceX | `--intelx-key` |

`--providers hibp,leakcheck` দিয়ে নির্দিষ্ট কয়েকটা provider-এ সীমিত করা যায়। কোনো provider-ই আসল পাসওয়ার্ড/leak করা ডেটা দেখায় না — শুধু "breach-এ পাওয়া গেছে কিনা" আর breach-এর নাম।

## Username reuse
GitHub-এ commit-email মিললে সেই username দিয়ে আরও অনেকগুলো সাইটে (GitLab, DockerHub, chess.com, X/Twitter, Instagram, Reddit, npm, PyPI, Keybase, HackerOne, Telegram, Steam) পাবলিক পেজ আছে কিনা যাচাই করে — এগুলো সবসময় "(possible)" হিসেবেই দেখানো হয়, কারণ একই username অন্য কারও হতে পারে। `--sites` দিয়ে তালিকা কমানো/বাড়ানো যায়।

## রঙিন severity
- গাঢ় লাল (CRITICAL): breach-এ পাওয়া গেছে, বা SPF `+all`
- লাল (HIGH): DMARC নেই বা `p=none`
- হলুদ (MEDIUM): SPF দুর্বল (`~all`) বা SPF/MX অনুপস্থিত
- সবুজ (LOW): DMARC `reject`, বা username-reuse এর মতো অনিশ্চিত/কম-ঝুঁকির তথ্য
- সায়ান (INFO): শুধু তথ্য (resolve, hosting, skipped check)

## Install / Remove
    apt install ./sa-osint_2.0.0_all.deb
    sa remove sa-osint

## Test
    python3 -m unittest discover -s tests -v
