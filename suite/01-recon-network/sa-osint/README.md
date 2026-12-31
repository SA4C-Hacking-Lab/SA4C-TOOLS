# T102 — sa-osint

একটা email দিয়ে পাবলিক তথ্যের ভিত্তিতে OSINT recon — mosint/Sherlock ঘরানার টুল,
কিন্তু পুরোপুরি নিজেদের লেখা কোড, কোনো pip dependency ছাড়া (শুধু Python standard
library)। mail security, GitHub-এর সাথে link এবং username reuse দেখায়।

## ব্যবহার
    sa-osint someone@example.com
    sa-osint someone@example.com --json
    sa-osint someone@example.com --evidence-out report.csv
    sa-osint someone@example.com --hibp-key YOUR_HIBP_KEY
    sa-osint someone@example.com --no-github --no-username
    sa-osint someone@example.com --sites gitlab,chess
    sa-osint --help

## কী কী চেক করে
- **EXPOSED_IN** — breach-log (leaked database) চেক; শুধু তখনই চলে যখন নিজের
  Have I Been Pwned API key `--hibp-key` বা `SA_HIBP_KEY` env var দিয়ে দেওয়া হয়।
  Key না থাকলে স্পষ্টভাবে "skipped" দেখাবে — fake ফলাফল বানায় না, আর কোনো leaked
  credential dump bundle এই টুলে নেই।
- **HAS_PROFILE** — Gravatar-এ public profile/avatar আছে কিনা, থাকলে self-reported
  display name।
- **COMMITS_AS** — GitHub-এর public commit search API দিয়ে এই email দিয়ে commit
  করা কোনো account আছে কিনা (GitHub-ই email-কে username-এর সাথে link করে দেয়,
  এটা অনুমান নয়)।
- **SAME_USERNAME_AT** — ওই username (বা email-এর local part) দিয়ে GitLab,
  Chess.com, Docker Hub-এ account আছে কিনা — সবসময় "(possible)" ট্যাগসহ, কারণ
  একই username অন্য কারও হতে পারে।
- **USES_DOMAIN** — domain-এর MX, SPF, DMARC record (নিজে লেখা ছোট্ট DNS client
  দিয়ে, কোনো বাড়তি লাইব্রেরি ছাড়া) এবং A record থেকে resolve হওয়া IP + সেটা কোন
  ASN/provider-এ হোস্ট হচ্ছে (ipwho.is দিয়ে, best-effort)।

## অপশন
    --timeout SEC        প্রতি request-এর সময়সীমা (default 5.0s)
    --dns-resolver IP     কোন DNS resolver ব্যবহার হবে (default 1.1.1.1)
    --no-github          GitHub commit-email lookup বাদ দিন
    --no-username        username-reuse চেক বাদ দিন
    --sites LIST         কোন সাইটে username চেক হবে (default gitlab,chess,dockerhub)
    --hibp-key KEY        breach-log চেকের জন্য নিজের HIBP API key
    --json               JSON আউটপুট
    --evidence-out FILE   সব evidence flat CSV করে ফাইলে লিখবে

## Output
Screenshot-এ mosint-এর মতো দেখতে একটা ASCII tree, প্রতিটা fact-এর পাশে `[ev_N]`
নম্বর, আর অনুমান-ভিত্তিক মিলের পাশে `(possible)`।

## নৈতিকতা ও সীমা
- শুধু নিজের email/account, অথবা যেটা যাচাই করার অনুমতি আছে, তাতে ব্যবহার করুন।
- এখানে কোনো stolen-credential/infostealer log ডেটাসেট embed করা নেই এবং কখনো
  করা হবে না — breach-check সম্পূর্ণ optional এবং শুধু ব্যবহারকারীর নিজের,
  বৈধ API key দিয়ে চলে।
- সব network call দুটো ফাংশনের (fetch_url, dns_query) ভেতর দিয়ে যায়, তাই এক
  জায়গায় নিয়ন্ত্রণ/নিরীক্ষণ করা যায়।
- username মিল মানেই একই ব্যক্তি নয় — তাই সবসময় "(possible)" ট্যাগ দেখানো হয়।

## Install / Remove
    apt install ./sa-osint_1.0.0_all.deb
    sa remove sa-osint

## Test (সব network call mock করা, device/internet ছাড়াই চলে)
    python3 -m unittest discover -s tests -v
