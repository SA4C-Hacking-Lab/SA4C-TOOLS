# T057 — sa-git-big
git history-র সবচেয়ে বড় ফাইল (read-only)।

## ব্যবহার
    sa-git-big -n 20

সব অপশন: `sa-git-big --help`

## সীমা (সৎভাবে)
অসংকুচিত আকার দেখায়; history বদলায় না।

## Install / Remove
    apt install ./sa-git-big_1.0.0_all.deb
    sa remove sa-git-big

## Test
    python3 -m unittest discover -s tests -v
