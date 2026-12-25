# T036 — sa-dirdiff
দুটি folder কীভাবে আলাদা তা দেখায়। **শুধু পড়ে, কিছু বদলায় না।**

## ব্যবহার
    sa-dirdiff folderA folderB
    sa-dirdiff A B -q                      # শুধু সংখ্যা
    sa-dirdiff A B -u                      # বদলানো text ফাইলের লাইন-পার্থক্যও (ফাইল-প্রতি ২০ লাইন)
    sa-dirdiff A B -x "*.log" -x .git
    sa-dirdiff A B --fast                  # দ্রুত: বিষয়বস্তু না পড়ে আকার ও সময় দেখে
    sa-dirdiff A B --json
    sa-dirdiff --help

আউটপুট: `only in A`, `only in B`, `different` (বিষয়বস্তু আলাদা), `type` (এক জায়গায় ফাইল, অন্যখানে folder বা link), `exec bit` (শুধু চালানোর অনুমতি আলাদা)। Exit 0 = অভিন্ন, 1 = পার্থক্য আছে, 2 = ত্রুটি।

## কী নিশ্চিত
- ডিফল্টে **প্রতিটি ফাইল byte-by-byte মেলানো হয়**, তারিখ নয়। একই বিষয়বস্তু কিন্তু আলাদা তারিখ = অভিন্ন; একই আকার ও তারিখ কিন্তু আলাদা বিষয়বস্তু = আলাদা (ধরা পড়ে)।
- Symlink অনুসরণ করে না; link-এর গন্তব্য-নাম মেলায়।
- কোনো folder পড়া না গেলে "পার্থক্য" না বলে ত্রুটি দেখায়।

## সীমা
- বড় ফাইলে সব পড়তে সময় লাগে; `--fast` দিলে বিষয়বস্তু বদলে আকার-সময় একই থাকলে ধরা পড়ে না (২ সেকেন্ড সহনসীমা)।
- নাম বদলে যাওয়া ফাইল চেনে না (দুটি আলাদা পার্থক্য হিসেবে দেখায়)।
- মালিক, গ্রুপ, পূর্ণ অনুমতি বা পরিবর্তনের সময় নিজে পার্থক্য ধরে না (শুধু executable bit)।
- `-u` শুধু ১ MB পর্যন্ত text ফাইলে; binary ফাইলে "binary files differ"।

## Install / Remove
    apt install ./sa-dirdiff_1.0.0_all.deb
    sa remove sa-dirdiff

## Test
    python3 -m unittest discover -s tests -v
