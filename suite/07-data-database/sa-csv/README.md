# T006 — sa-csv
Header row আছে এমন UTF-8 CSV থেকে বাছাই, filter, sort ও summary। মূল ফাইল বদলায় না। Offline।

## ব্যবহার
    sa-csv data.csv --names
    sa-csv data.csv -w city=Dhaka -s age -r -n 10 -c name,age
    sa-csv data.tsv -d tab --stats price
    sa-csv data.csv -w name~kar > result.csv
    sa-csv --help

- পুরো ফাইল memory-তে পড়ে, তাই অনেক বড় ফাইলের জন্য নয়।
- `> result.csv` দিয়ে input ফাইলের নাম দেবেন না; shell আগেই সেটি খালি করে দেয়।
- CSV spreadsheet-এ খুললে `=` দিয়ে শুরু cell formula হিসেবে চলতে পারে; টুল তা বদলায় না।

## Install / Remove
    apt install ./sa-csv_1.0.0_all.deb
    sa remove sa-csv

## Test
    python3 -m unittest discover -s tests -v
