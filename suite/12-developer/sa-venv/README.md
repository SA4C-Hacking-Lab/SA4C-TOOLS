# T016 — sa-venv
নাম দিয়ে Python virtual environment বানানো, চালানো ও মোছা।

## ব্যবহার
    sa-venv create web
    sa-venv run web pip install requests
    sa-venv run web python app.py
    . "$(sa-venv path web)/bin/activate"
    sa-venv list
    sa-venv remove web --yes
    sa-venv --help

- Environment থাকে `$SA_VENVS` বা `~/.sa-venvs`-এ। Shared storage-এ রাখবেন না; সেখানে symlink/execute চলে না।
- pip install-এর জন্য internet লাগে; কিছু package Android-এ compile না-ও হতে পারে।
- Python upgrade হলে পুরোনো environment নতুন করে বানাতে হতে পারে।

## Install / Remove
    apt install ./sa-venv_1.0.0_all.deb
    sa remove sa-venv        # environment-গুলো থেকে যায়

## Test
    python3 -m unittest discover -s tests -v
