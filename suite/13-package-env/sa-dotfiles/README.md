# T067 — sa-dotfiles
config ফাইল এক folder-এ রেখে symlink।

## ব্যবহার
    sa-dotfiles add ~/.bashrc
    sa-dotfiles status
    sa-dotfiles link --backup

সব অপশন: `sa-dotfiles --help`

## সীমা (সৎভাবে)
শুধু home-এর সাধারণ ফাইল। store-এ গোপন key রাখলে সেটা কোথাও push করবেন না।

## Install / Remove
    apt install ./sa-dotfiles_1.0.0_all.deb
    sa remove sa-dotfiles

## Test
    python3 -m unittest discover -s tests -v
