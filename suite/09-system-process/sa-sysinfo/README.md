# T008 — sa-sysinfo
Device, CPU, memory, swap, uptime ও storage এক পাতায়। Read-only, offline। serial number বা IMEI সংগ্রহ করে না।

## ব্যবহার
    sa-sysinfo
    sa-sysinfo ~ /sdcard
    sa-sysinfo --json
    sa-sysinfo --help

Android কিছু তথ্য লুকাতে পারে; তখন `unavailable` দেখায়। PRoot-এর ভেতরে কিছু মান আসল device-এর নাও হতে পারে।
Shell, tool ও dependency-র রিপোর্টের জন্য repo-র `tools/environment/env-report.sh` ব্যবহার করুন।

## Install / Remove
    apt install ./sa-sysinfo_1.0.0_all.deb
    sa remove sa-sysinfo

## Test
    python3 -m unittest discover -s tests -v
