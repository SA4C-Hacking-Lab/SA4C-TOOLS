# T046 — sa-jobs
background job চালু, তালিকা, log ও বন্ধ।

## ব্যবহার
    sa-jobs start web -- python -m http.server
    sa-jobs list
    sa-jobs log web
    sa-jobs stop web
    sa-jobs remove web

সব অপশন: `sa-jobs --help`

## সীমা (সৎভাবে)
Android app বন্ধ করলে বা reboot-এ job বন্ধ হবে (তখন `lost` দেখায়)। log ঘোরানো হয় না।

## Install / Remove
    apt install ./sa-jobs_1.0.0_all.deb
    sa remove sa-jobs

## Test
    python3 -m unittest discover -s tests -v
