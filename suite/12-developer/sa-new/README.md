# T018 — sa-new
তৈরি template থেকে ছোট project শুরু করা। Offline।

## ব্যবহার
    sa-new python myapp
    sa-new web mysite
    sa-new bash mytool
    sa-new python myapp -d ~/projects
    sa-new --help

- Template: `python` (CLI + test), `web` (HTML/CSS/JS), `bash`।
- আগে থেকে থাকা folder-এ লেখে না। Git repo নিজে থেকে বানায় না।

## Install / Remove
    apt install ./sa-new_1.0.0_all.deb
    sa remove sa-new

## Test
    python3 -m unittest discover -s tests -v
