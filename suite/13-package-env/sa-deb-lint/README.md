# T027 — sa-deb-lint
`.deb` ফাইল ও Termux-ধরনের `build.sh` recipe যাচাই করে। কিছু install বা চালায় না; recipe শুধু পাঠ্য হিসেবে পড়ে।

## ব্যবহার
    sa-deb-lint package.deb
    sa-deb-lint packages/*/build.sh
    sa-deb-lint pkg.deb --prefix data/data/com.sa4c.liton/files/usr
    sa-deb-lint debian-style.deb --no-prefix-check
    sa-deb-lint --help

## কী ধরে
- Control ফাইলের ভুল: প্রয়োজনীয় field, নাম, version, architecture, Depends-এর গঠন।
- ফাইল ভুল জায়গায় যাচ্ছে (app prefix-এর বাইরে), `..` বা absolute path, setuid, সবার লেখার অধিকার, device/pipe, ভাঙা বা বাইরে যাওয়া symlink, hard link (Android-এ চলে না), একই ফাইল দুবার।
- Script-এর `#!/bin/bash`, `#!/usr/bin/env` — এই পথগুলো Android-এ সাধারণত নেই।
- `postinst` ইত্যাদি maintainer script আছে কি না (শুধু জানায়; install-এর সময় চলে, তাই আগে পড়ুন)।
- Recipe: HOMEPAGE/LICENSE/VERSION ইত্যাদি, source-এর SHA256, `http://`, `sudo`, `curl | sh`, `/usr/...` জাতীয় স্থির পথ।

Exit: 0 কোনো error/warning নেই, 1 আছে, 2 ফাইল পড়া যায়নি। `info` বার্তা exit বদলায় না।

## সীমা
- zstd-সংকুচিত অংশ পড়তে পারে না (জানায়, ভুল বলে না)। বর্তমান Termux/SA4C `.deb` gzip বা xz।
- পূর্ণ Debian `lintian` নয়; নীতি-সংক্রান্ত অনেক নিয়ম নেই।
- ৩০০ MB-এর বেশি অংশ বা ৪ GB-এর বেশি খুললে থেমে যায়।
- Package নিরাপদ বলে প্রমাণ করে না, শুধু সাধারণ ভুল ধরে।

## Install / Remove
    apt install ./sa-deb-lint_1.0.0_all.deb
    sa remove sa-deb-lint

## Test
    python3 -m unittest discover -s tests -v
