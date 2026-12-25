# T058 — sa-db-backup
চালু database-এরও সঙ্গতিপূর্ণ backup ও integrity যাচাই।

## ব্যবহার
    sa-db-backup backup app.db app-backup.db
    sa-db-backup verify app-backup.db

সব অপশন: `sa-db-backup --help`

## সীমা (সৎভাবে)
শুধু SQLite; আগের backup কখনো overwrite হয় না; encryption নেই।

## Install / Remove
    apt install ./sa-db-backup_1.0.0_all.deb
    sa remove sa-db-backup

## Test
    python3 -m unittest discover -s tests -v
