# T094 — sa-git-backup
repo-র history এক ফাইলে backup ও restore পরীক্ষা।

## ব্যবহার
    sa-git-backup backup myrepo myrepo.bundle
    sa-git-backup verify myrepo.bundle

সব অপশন: `sa-git-backup --help`

## সীমা (সৎভাবে)
commit না করা ও untracked ফাইল, LFS, submodule, hooks থাকে না।

## Install / Remove
    apt install ./sa-git-backup_1.0.0_all.deb
    sa remove sa-git-backup

## Test
    python3 -m unittest discover -s tests -v
