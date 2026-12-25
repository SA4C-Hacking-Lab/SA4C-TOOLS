# T068 — sa-cron
cron ধাঁচের সময়সূচি, foreground-এ।

## ব্যবহার
    sa-cron add '*/15 * * * *' 'sa-netcheck'
    sa-cron list
    sa-cron run

সব অপশন: `sa-cron --help`

## সীমা (সৎভাবে)
`run` চালু থাকলেই কাজ করে; ফোন ঘুমালে বা app বন্ধ হলে মিস হওয়া কাজ পরে চলে না।

## Install / Remove
    apt install ./sa-cron_1.0.0_all.deb
    sa remove sa-cron

## Test
    python3 -m unittest discover -s tests -v
