# T095 — sa-csv2db
CSV থেকে নতুন SQLite database।

## ব্যবহার
    sa-csv2db data.csv data.db -t sales

সব অপশন: `sa-csv2db --help`

## সীমা (সৎভাবে)
সব মান TEXT; আগের database-এ যোগ করে না।

## Install / Remove
    apt install ./sa-csv2db_1.0.0_all.deb
    sa remove sa-csv2db

## Test
    python3 -m unittest discover -s tests -v
