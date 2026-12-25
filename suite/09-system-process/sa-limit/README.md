# T045 — sa-limit
timeout, CPU, memory ও ফাইল-আকারের সীমা দিয়ে command চালানো।

## ব্যবহার
    sa-limit -t 10 -- python job.py
    sa-limit --cpu 5 --memory 512 -- ./run.sh

সব অপশন: `sa-limit --help`

## সীমা (সৎভাবে)
নতুন session-এ পালিয়ে যাওয়া child process timeout-এ মরে না; এটি sandbox নয়।

## Install / Remove
    apt install ./sa-limit_1.0.0_all.deb
    sa remove sa-limit

## Test
    python3 -m unittest discover -s tests -v
