# T025 — sa-logcat
Android logcat priority, tag, process বা লেখা দিয়ে ছেঁকে দেখায়; সংরক্ষিত log ফাইলও পড়ে। শুধু পড়ে, কিছু বদলায় না।

## ব্যবহার
    sa-logcat -p W                      # warning ও তার ওপরের
    sa-logcat -t MyApp -t OkHttp -p D
    sa-logcat --pid 1234 -g timeout
    sa-logcat -f -p E                   # নতুন log চলতে থাকে, Ctrl+C-তে থামে
    sa-logcat saved.log -p E -n 0
    sa-logcat --help

## অনুমতি (গুরুত্বপূর্ণ)
Android সাধারণত app-কে শুধু নিজের log পড়তে দেয়। অন্য app-এর log পড়তে `READ_LOGS` অনুমতি লাগে, যা ব্যবহারকারী বা
`adb` থেকে দিতে হয়। অনুমতি না থাকলে খালি বা সীমিত ফল আসতে পারে। এই টুল সেই অনুমতি নিজে নেয় না।
Log-এ ব্যক্তিগত তথ্য থাকতে পারে; অন্যকে পাঠানোর আগে দেখে নিন।

## যাচাই বাকি
Test পরিবেশে আসল Android `logcat` নেই; test নকল `logcat` ও log ফাইল দিয়ে করা। আসল ফোনে চালিয়ে যাচাই করা হয়নি।
Terminal-এর escape code বাদ দেওয়া হয়। শুধু `threadtime` format বোঝে।

## Install / Remove
    apt install ./sa-logcat_1.0.0_all.deb
    sa remove sa-logcat

## Test
    python3 -m unittest discover -s tests -v
