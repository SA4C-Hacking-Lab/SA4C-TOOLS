# T001 — sa-unpack

অচেনা zip/tar ফাইল নিরাপদে দেখা, যাচাই করা ও খোলার টুল। Internet লাগে না।

## ব্যবহার
    sa-unpack list    project.zip
    sa-unpack check   project.tar.gz
    sa-unpack extract project.zip -d myproject
    sa-unpack --help

## নিরাপত্তা
- `..`, absolute path, symlink/hardlink/device, encrypted entry, নামের control character থাকলে পুরো archive বাতিল।
- Default সীমা 1024 MB ও 20000 entry (`--max-mb`, `--max-files`)।
- শুধু নতুন বা খালি folder-এ খোলে; ব্যর্থ হলে আংশিক ফাইল রাখে না।
- 7z/rar সমর্থন করে না।

## Install / Remove
    apt install ./sa-unpack_1.0.0_all.deb     # local file
    sa install sa-unpack                      # SA4C repo-তে publish হওয়ার পরে
    sa remove sa-unpack

`sa install ./file.deb` কাজ করে না, কারণ বর্তমান `sa` প্রথমে `apt-cache show` দিয়ে নাম খোঁজে।

## Test
    python3 -m unittest discover -s tests -v
