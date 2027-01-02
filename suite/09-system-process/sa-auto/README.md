# sa-auto
সময়, ব্যাটারি, চার্জার বা Wi-Fi ঘটনায় কমান্ড চালানো।

## ব্যবহার
    sa-auto add low --when battery-below --value 20 -- sh low.sh
    sa-auto add night --when at --value 02:00 -- sh backup.sh
    sa-auto status
    sa-auto run

## সীমা
- `sa-auto run` চালু থাকলেই কাজ হয়; Android অ্যাপ বন্ধ করলে থেমে যায়। বুটে নিজে চালু হয় না।
- অনেক ফোনে ব্যাটারি/নেটওয়ার্ক তথ্য পড়া যায় না; আগে `sa-auto status` দেখুন (Wi-Fi-র জন্য sa install net-tools)।
- ঘুমন্ত ফোনে সময় পিছিয়ে যেতে পারে; `at` মিনিটটা পার হলে সেদিন বাদ যায়।
- Wi-Fi-র নাম (SSID) যাচাই করে না।

## Test
    python3 -m unittest discover -s tests -v
