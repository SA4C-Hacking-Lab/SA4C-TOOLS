# T082 — sa-awake
দীর্ঘ কাজে wake-lock ও শেষে জানানো।

## ব্যবহার
    sa-awake -- python build.py

সব অপশন: `sa-awake --help`

## সীমা (সৎভাবে)
termux-wake-lock/termux-notification থাকলেই ব্যবহার করে; SA4C app-এ এগুলো কাজ করে কি না এখনো পরীক্ষিত নয়। unlock পুরো app-এর lock ছাড়ে।

## Install / Remove
    apt install ./sa-awake_1.0.0_all.deb
    sa remove sa-awake

## Test
    python3 -m unittest discover -s tests -v
