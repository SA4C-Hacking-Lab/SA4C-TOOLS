# T013 — sa-fetch
HTTP/HTTPS থেকে download; থেমে গেলে আবার চালালে বাকি অংশ নামায়; SHA-256 মিলিয়ে দেখে।

## ব্যবহার
    sa-fetch https://example.com/file.zip
    sa-fetch URL -o name.zip --sha256 <64 hex>
    sa-fetch --help

- অসম্পূর্ণ অংশ `name.part` (ও `name.part.meta`)-এ থাকে।
- Server-এর ETag/Last-Modified বা আপনার `--sha256` না থাকলে resume না করে শুরু থেকে নামায়।
- পুরোনো ফাইল overwrite করে না। HTTPS থেকে HTTP redirect বাতিল।
- SHA-256 নিরাপদ উৎস থেকে নিন। checksum না মিললে download মুছে ফেলে।
- System proxy environment variable মানে।

## Install / Remove
    apt install ./sa-fetch_1.0.0_all.deb
    sa remove sa-fetch

## Test (internet লাগে না)
    python3 -m unittest discover -s tests -v
