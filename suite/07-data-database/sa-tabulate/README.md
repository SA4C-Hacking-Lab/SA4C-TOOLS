# T039 — sa-tabulate
text/CSV/TSV থেকে সাজানো table; বাংলা ও চওড়া অক্ষরের প্রস্থ হিসাব করে। ফাইল বদলায় না।

## ব্যবহার
    sa-tabulate data.txt
    sa-tabulate -d , -H data.csv
    sa-tabulate -d , -m data.csv > table.md

সব অপশন: `sa-tabulate --help`

## সীমা (সৎভাবে)
বাংলা যুক্তাক্ষরের প্রস্থ terminal/font ভেদে সামান্য সরতে পারে। ১০ MB পর্যন্ত।

## Install / Remove
    apt install ./sa-tabulate_1.0.0_all.deb
    sa remove sa-tabulate

## Test
    python3 -m unittest discover -s tests -v
