# T021 — sa-git-secrets
Commit করার আগে stage করা লেখায় key ও password খোঁজে। Offline। পাওয়া মান লুকিয়ে দেখায়।

## ব্যবহার
    git add .
    sa-git-secrets
    sa-git-secrets --all              # সব tracked ফাইল
    sa-git-secrets --install-hook     # প্রতি commit-এর আগে নিজে থেকে চলবে
    sa-git-secrets --help

- পরিচিত কিছু ধরন ও `password = "..."` জাতীয় লাইন ধরে; সব secret ধরতে পারবে না।
- Git history দেখে না। একবার push হওয়া key মুছলেই নিরাপদ হয় না; নতুন key নিন।
- ভুল সতর্কতা হলে সেই লাইনে `sa-allow-secret` লিখুন।
- Hook আগে থেকে থাকলে বদলায় না। `git commit --no-verify` hook এড়িয়ে যায়।

**যাচাই বাকি:** hook file আলাদাভাবে পরীক্ষিত; `git commit` থেকে সেটি চলে কি না ফোনে পরীক্ষা করুন।

## Install / Remove
    apt install ./sa-git-secrets_1.0.0_all.deb
    sa remove sa-git-secrets    # আগে .git/hooks/pre-commit মুছুন, নইলে commit আটকাবে

## Test
    python3 -m unittest discover -s tests -v
