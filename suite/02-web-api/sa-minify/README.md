# T087 — sa-minify
HTML/CSS সাবধানে ছোট করা।

## ব্যবহার
    sa-minify style.css -o style.min.css
    sa-minify index.html

সব অপশন: `sa-minify --help`

## সীমা (সৎভাবে)
`white-space: pre` CSS দেওয়া সাধারণ element-এর ফাঁকাও কমে যায়; JS ছোট করে না।

## Install / Remove
    apt install ./sa-minify_1.0.0_all.deb
    sa remove sa-minify

## Test
    python3 -m unittest discover -s tests -v
