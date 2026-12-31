# কীভাবে ব্যবহার করবেন

এই zip-টা সরাসরি `SA4C-Hacking-Lab/SA4C-TOOLS` রিপোর রুটে extract/upload করুন।
এতে দুটো জিনিস আছে:

1. `suite/01-recon-network/sa-netscan/` এবং `suite/01-recon-network/sa-osint/`
   — দুটো নতুন টুলের সব ফাইল (src, package, tests, README, CHANGELOG, tool.json)
2. `suite/catalog.json` — **আগের ২৮৫টা entry-সহ**, দুটো নতুন entry (sa-netscan,
   sa-osint) ইতিমধ্যে যোগ করা অবস্থায়। এই ফাইলটা পুরোনোটার জায়গায় বসে যাবে
   (overwrite), আলাদা করে হাতে এডিট করার দরকার নেই।

## ধাপ
1. GitHub-এ `SA4C-TOOLS` রিপোর রুটে গিয়ে **Add file → Upload files**
2. এই zip extract করে ভেতরের `suite` ফোল্ডারটা (এবং চাইলে এই
   README-UPLOAD.md বাদ দিয়ে) drag করে দিন, যাতে পাথ মিলে গিয়ে পুরোনো
   `suite/catalog.json`-এর জায়গায় নতুনটা বসে
3. Commit করুন
4. `SA4C-Hacking-Lab/SA4C-PACKAGES` রিপোতে গিয়ে Actions → **"Build SA4C tool
   suite packages"** → **Run workflow**
5. সফল হলে ফোনে:
       sa update
       sa install sa4c-netscan
       sa install sa4c-osint

## যাচাই করা অবস্থা
- `sa-netscan`: ১৬টা টেস্ট পাস (host-tested)
- `sa-osint`: ২১টা টেস্ট পাস, GitHub-এর live API দিয়েও একবার সত্যিকার চেক
  করা হয়েছে (host-tested)
- দুটোই এখনো আসল ফোনে/Termux-এ device-test করা হয়নি — প্রথমবার চালিয়ে কোনো
  সমস্যা পেলে জানাবেন।
