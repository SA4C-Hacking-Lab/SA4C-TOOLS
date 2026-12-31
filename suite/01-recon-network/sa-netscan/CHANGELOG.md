# Changelog — sa-netscan

## 2.0.0
- পূর্ণাঙ্গ Wi-Fi/LAN analysis: ping sweep + ARP/neighbor cache থেকে connected device আবিষ্কার।
- প্রতিটা device-এর IP, MAC, best-effort vendor (OUI table) দেখানো।
- প্রতিটা device-এ TCP port scan; router (default gateway) আলাদাভাবে শনাক্ত করে তার জন্য বড়, router/IoT-কেন্দ্রিক port list স্ক্যান।
- severity-ভিত্তিক রঙিন আউটপুট (critical/high/medium/low/info), `--no-color`/`--json`/`--force-color`।
- ঐচ্ছিক Termux:API SSID/সিগন্যাল তথ্য।
- `--cidr`, `--ports`, `--no-ping`, `--router-only`, `--max-hosts`, timeouts, thread-count কনফিগারযোগ্য।

## 1.0.0
- প্রাথমিক সংস্করণ: host/port discovery (T101)।
