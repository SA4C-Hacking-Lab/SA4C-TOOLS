# T096 — sa-crashsum
stack trace দল করে দেখানো।

## ব্যবহার
    sa-crashsum crash.log
    logcat -d | sa-crashsum

সব অপশন: `sa-crashsum --help`

## সীমা (সৎভাবে)
সাধারণ Java ও Python format; 'Caused by' আলাদা ধরন হিসেবে গোনা হয়; native crash ধরে না।

## Install / Remove
    apt install ./sa-crashsum_1.0.0_all.deb
    sa remove sa-crashsum

## Test
    python3 -m unittest discover -s tests -v
