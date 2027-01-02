# sa-evidence
ঘটনার প্রমাণ ফাইল হ্যাশ-চেইন খাতাসহ রাখা, পরে বদল ধরা।

## ব্যবহার
    sa-evidence new hack2027
    sa-evidence add hack2027 auth.log screenshot.png --note "রাত ২টার লগ"
    sa-evidence verify hack2027 --head HASH
    sa-evidence export hack2027 case.zip

## সীমা
- বদল আটকায় না, ধরতে সাহায্য করে; head অন্য কোথাও টুকে না রাখলে পুরো খাতা নতুন করে লেখা ধরা যাবে না।
- সময় ফোনের ঘড়ির; আইনি গ্রহণযোগ্যতার নিশ্চয়তা নেই।
- ফাইল এনক্রিপ্ট হয় না (দরকার হলে sa-pqlock)।

## Test
    python3 -m unittest discover -s tests -v
