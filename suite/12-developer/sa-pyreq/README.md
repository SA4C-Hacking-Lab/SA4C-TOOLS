# T053 — sa-pyreq
Python import থেকে তৃতীয় পক্ষের package তালিকা।

## ব্যবহার
    sa-pyreq .
    sa-pyreq src --pin -o requirements.txt

সব অপশন: `sa-pyreq --help`

## সীমা (সৎভাবে)
import নাম থেকে অনুমান; ফলটা দেখে নিন। dynamic import ধরা পড়ে না।

## Install / Remove
    apt install ./sa-pyreq_1.0.0_all.deb
    sa remove sa-pyreq

## Test
    python3 -m unittest discover -s tests -v
