# Changelog — sa-osint

## 2.0.0
- Breach check এখন multi-provider: HIBP + LeakCheck + DeHashed + IntelligenceX (প্রতিটা ঐচ্ছিক, নিজস্ব key-গেটেড, key না থাকলে gracefully skip)।
- Username-reuse checklist বাড়িয়ে ১৩টা সাইটে (আগে ছিল gitlab/chess.com/dockerhub)।
- পুরো রিপোর্ট এখন severity-ভিত্তিক রঙিন (critical=গাঢ় লাল ... info=সায়ান), `--no-color`/`--json`/`--force-color`।
- SPF/DMARC severity-নির্ভর ব্যাখ্যা (যেমন `+all`, `p=none` আলাদাভাবে চিহ্নিত)।
- `--providers`, `--sites` দিয়ে কাস্টমাইজযোগ্য।

## 1.0.0
- প্রাথমিক সংস্করণ: email OSINT recon, শুধু HIBP (ঐচ্ছিক) breach check (T102)।
