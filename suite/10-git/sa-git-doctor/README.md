# T020 — sa-git-doctor
Git repo-র সাধারণ সমস্যা দেখায়। কিছু বদলায় না, network ব্যবহার করে না।

## ব্যবহার
    sa-git-doctor
    sa-git-doctor ~/projects/app --json
    sa-git-doctor --help

- দেখে: identity, অসমাপ্ত merge/rebase, index.lock, detached HEAD, remote/upstream, unpushed/behind,
  uncommitted, URL-এ credential, সন্দেহজনক নামের tracked ফাইল, 50 MB+ ফাইল, stash, .gitignore।
- unpushed/behind শেষ `git fetch`-এর তথ্য অনুযায়ী।
- ফাইলের ভেতরে secret খোঁজে না এবং পুরোনো history দেখে না।
- অচেনা উৎস থেকে copy করা `.git` folder-সহ project-এ git command চালানো ঝুঁকিপূর্ণ (repo config-এর filter চলতে পারে)।

**যাচাই বাকি:** test পরিবেশের git repo-র বেশিরভাগ setting উপেক্ষা করে, তাই repo-র `core.fsmonitor` না চলার
পরীক্ষাটি সেখানে প্রমাণ হিসেবে ধরা যায় না। টুল command-এ এটি বন্ধ করে দেয়।

## Install / Remove
    apt install ./sa-git-doctor_1.0.0_all.deb
    sa remove sa-git-doctor

## Test
    python3 -m unittest discover -s tests -v
