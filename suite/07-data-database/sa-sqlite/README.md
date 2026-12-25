# T022 — sa-sqlite
SQLite database দেখা, query চালানো ও CSV/JSON-এ export। Database read-only খোলে। Offline।

## ব্যবহার
    sa-sqlite app.db tables
    sa-sqlite app.db schema users
    sa-sqlite app.db show users -n 20
    sa-sqlite app.db query 'SELECT name FROM users WHERE id > 5'
    sa-sqlite app.db show users -f csv -o users.csv
    sa-sqlite --help

- শুধু পড়ার query চলে; INSERT/UPDATE/DELETE/ATTACH/PRAGMA বাতিল।
- `-o` আগে থেকে থাকা ফাইল overwrite করে না।
- WAL mode-এর database চালু অবস্থায় থাকলে SQLite পাশে `-wal`/`-shm` ফাইল ব্যবহার করে;
  read-only folder-এ সেটি না খুলতে পারে।
- Encrypted database সমর্থন করে না।

## Install / Remove
    apt install ./sa-sqlite_1.0.0_all.deb
    sa remove sa-sqlite

## Test
    python3 -m unittest discover -s tests -v
