# T005 — sa-trash
ফাইল বা folder সরাসরি না মুছে trash-এ সরায়, পরে ফিরিয়ে আনা যায়। Offline।

## ব্যবহার
    sa-trash put old.txt myfolder
    sa-trash list
    sa-trash restore <id> [--to newpath]
    sa-trash empty --older 30          # শুধু দেখায়
    sa-trash empty --older 30 --yes    # স্থায়ীভাবে মোছে
    sa-trash --help

- Trash: `$SA_TRASH`, না থাকলে `~/.sa-trash`।
- অন্য filesystem-এর ফাইল (যেমন shared storage) copy করে সরায় না, বাতিল করে। সেখানে কাজ করতে সেই
  storage-এর একটি folder `SA_TRASH` হিসেবে দিন।
- Restore কখনো overwrite করে না। home, `/`, trash folder নিজে সরানো যায় না।
- `rm`-এর বিকল্প হিসেবে নিজে থেকে কিছু বদলে দেয় না। Trash-এ থাকা ফাইল জায়গা নেয়।

## Install / Remove
    apt install ./sa-trash_1.0.0_all.deb
    sa remove sa-trash        # trash folder থেকে যায়

## Test
    python3 -m unittest discover -s tests -v
