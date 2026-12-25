# T083 — sa-phantom
background process বন্ধ হওয়ার সম্ভাব্য কারণ।

## ব্যবহার
    sa-phantom

সব অপশন: `sa-phantom --help`

## সীমা (সৎভাবে)
কেন একটি process মরেছে তা প্রমাণ করতে পারে না; কোনো setting নিজে বদলায় না।

## Install / Remove
    apt install ./sa-phantom_1.0.0_all.deb
    sa remove sa-phantom

## Test
    python3 -m unittest discover -s tests -v
