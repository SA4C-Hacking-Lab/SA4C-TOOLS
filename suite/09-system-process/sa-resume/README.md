# sa-resume
দীর্ঘ কাজ ধাপে ভাগ করে চালানো; বন্ধ হলে অসমাপ্ত ধাপ থেকে আবার।

## ব্যবহার
    sa-resume new build steps.txt     # প্রতি লাইনে একটি কমান্ড
    sa-resume run build --retry 2
    sa-resume status build
    sa-resume all

## সীমা
- বন্ধ হওয়া ধাপটি শুরু থেকে আবার চলে, তাই ধাপ এমন হোক যা দুবার চালালে ক্ষতি নেই।
- প্রতিটি ধাপ আলাদা shell; cd/export পরের ধাপে থাকে না।
- নিজে থেকে চালু হয় না; `sa-resume all` আপনাকে চালাতে হবে।

## Test
    python3 -m unittest discover -s tests -v
