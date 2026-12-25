# T030 — sa-help
SA4C-এর সব টুল এক জায়গায় খুঁজে পাওয়ার জন্য: তালিকা, খোঁজা, কীভাবে ব্যবহার করতে হয়। Internet লাগে না।

## ব্যবহার
    sa-help
    sa-help search csv
    sa-help search git secret
    sa-help show sa-yaml
    sa-help --json search port
    sa-help --help

- তালিকা প্রতিবার build-এ প্রতিটি টুলের README থেকে নিজে তৈরি হয়, তাই টুলের সাথে মিলে থাকে।
- খোঁজায় সব শব্দ মিলতে হবে; নাম মিললে ওপরে আসে। বাংলা ও ইংরেজি দুটোতেই খোঁজা যায়।
- `(not installed)` মানে টুলটি এই device-এর PATH-এ নেই।
- শুধু বর্ণনা দেখায়; কোনো টুল নিজে চালায় না।

## Install / Remove
    apt install ./sa-help_1.0.0_all.deb
    sa remove sa-help

## Test
    python3 -m unittest discover -s tests -v
