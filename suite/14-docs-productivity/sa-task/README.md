# T029 — sa-task
প্রকল্পের কাজগুলো (build, test, deploy…) নাম দিয়ে চালায়। কাজ লেখা থাকে `sa-tasks.toml`-এ (Python 3.11+ লাগে)।

## ফাইল
    [tasks.lint]
    desc = "কোড পরীক্ষা"
    run = "sa-pycheck ."

    [tasks.test]
    desc = "test চালাও"
    deps = ["lint"]
    run = ["python3 -m unittest", "echo সব ঠিক"]
    env = { APP_MODE = "test" }
    cwd = "src"          # প্রকল্পের ভেতরের folder
    timeout = 120        # সেকেন্ড

## ব্যবহার
    sa-task list
    sa-task show test
    sa-task run test
    sa-task run test --dry-run
    sa-task run test -- -k name      # বাড়তি argument শেষ command-এ নিরাপদে যোগ হয়
    sa-task --file other.toml run test

## নিরাপত্তা (গুরুত্বপূর্ণ)
- **Task-এর command শেল-এ হুবহু চলে, ঠিক Makefile-এর মতো।** অচেনা বা অবিশ্বস্ত `sa-tasks.toml` চালাবেন না।
- `--` এর পরের argument শেলের বিশেষ চিহ্নসহ quote করা হয়, তাই `; rm …` জাতীয় লেখা চলে না।
- ফাইল চালানোর আগে পুরো যাচাই হয়: অচেনা key (বানান ভুল ধরে), না-থাকা dependency, loop, ভুল `cwd` (`..`, absolute, বাইরের symlink)।
- শুধু বর্তমান folder-এর ফাইল খোঁজে; উপরের folder-এ খোঁজে না।
- সময় শেষ হলে (`timeout`) পুরো process দল বন্ধ করে, exit 124। Ctrl+C-তে বন্ধ হয়, exit 130।
- Dependency একবারই চলে; একটি ব্যর্থ হলে বাকিগুলো থামে এবং সেই command-এর exit code ফেরত আসে।

## Install / Remove
    apt install ./sa-task_1.0.0_all.deb
    sa remove sa-task

## Test
    python3 -m unittest discover -s tests -v
