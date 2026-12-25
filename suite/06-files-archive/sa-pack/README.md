# T002 — sa-pack
Folder থেকে reproducible zip বা tar.gz বানায়: একই content ও executable bit হলে একই Python/zlib-এ একই ফাইল।

## ব্যবহার
    sa-pack myproject myproject.zip
    sa-pack myproject out.tar.gz -x '*.log'
    sa-pack --help

- `myproject/.saignore`-এ প্রতি লাইনে একটি pattern (`!` negation নেই)।
- Default-এ বাদ: .git, __pycache__, *.pyc, .env, .env.*, *.jks, *.keystore, id_rsa, id_ed25519।
  এটি পূর্ণ secret scanner নয়। সব রাখতে `--no-default-ignore`।
- Symlink ও খালি folder রাখা হয় না। পুরোনো output overwrite হয় না।

## Install / Remove
    apt install ./sa-pack_1.0.0_all.deb
    sa remove sa-pack

## Test
    python3 -m unittest discover -s tests -v
