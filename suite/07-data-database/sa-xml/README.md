# T037 — sa-xml
XML যাচাই, সাজানো (format) ও খোঁজা। ফাইল কখনো বদলায় না; ফল পর্দায় আসে।

## ব্যবহার
    sa-xml check data.xml                                  # সঠিক গঠন? সারাংশ
    sa-xml fmt data.xml > pretty.xml
    sa-xml query data.xml ".//item[@id='3']/title"         # লেখা
    sa-xml query data.xml ".//link" --attr href            # বৈশিষ্ট্যের মান
    sa-xml query data.xml ".//item" --count
    sa-xml query feed.xml ".//a:entry" --ns a=http://www.w3.org/2005/Atom --xml
    sa-xml --help

## নিরাপত্তা
- **`DOCTYPE` ও `ENTITY` ঘোষণা প্রত্যাখ্যান করা হয়।** এগুলো "entity bomb" (ছোট ফাইল যা বিশাল হয়ে ফোলে) ও অন্য ফাইল পড়ানোর আক্রমণে ব্যবহৃত হয়। নিরীহ `DOCTYPE` (যেমন plist) শুধু `check`/`query`-তে `--allow-doctype` দিয়ে অনুমোদিত; `ENTITY` কখনোই নয়।
- ২০ MB-এর বড় ফাইল ও ২০০ স্তরের বেশি nesting প্রত্যাখ্যাত।
- বাইরের কোনো ফাইল বা ঠিকানা কখনো খোলা হয় না।

## `fmt` সম্পর্কে সৎ কথা
- **উপাদানের মাঝের ফাঁকা অংশ (whitespace) বদলায়।** যেখানে সেই ফাঁকা অংশ অর্থবহ (পাঠ্যের মাঝে মিশ্র বিষয়বস্তু), সেখানে সাবধান।
- Output নিজেই আবার পড়ে মূলের সাথে অর্থ মেলায়; না মিললে বা কোনো namespace ঘোষণা (`xmlns:xs=...`, যা শুধু মানের ভেতরে ব্যবহৃত হতে পারে) হারাতে হলে **ছাপে না, ত্রুটি দেখায়।**
- Comment ও processing instruction (root-এর বাইরেরগুলোসহ) থাকে। `<![CDATA[...]]>` সাধারণ escaped লেখা হয় (অর্থ একই)। Encoding UTF-8-এ বদলায়; `standalone` ঘোষণা বাদ পড়ে।
- `DOCTYPE` থাকলে `fmt` অস্বীকার করে (বাদ পড়ত)।

## `query` সম্পর্কে
`ElementTree`-এর সীমিত path ভাষা: `.//tag`, `tag/sub`, `[@attr='v']`, `[1]`। পূর্ণ XPath নয় (যেমন `@attr` সরাসরি নির্বাচন নেই, তার জন্য `--attr`)। Path root element থেকে শুরু; `/` দিয়ে শুরু করা যায় না। Namespace-যুক্ত নথিতে `--ns` লাগে।

## সীমা
- Android-এর binary `AndroidManifest.xml` পড়ে না (সেটির জন্য `sa-apk-info`)।
- XSD/DTD দিয়ে বৈধতা যাচাই করে না, শুধু "well-formed" কি না।

## Install / Remove
    apt install ./sa-xml_1.0.0_all.deb
    sa remove sa-xml

## Test
    python3 -m unittest discover -s tests -v
