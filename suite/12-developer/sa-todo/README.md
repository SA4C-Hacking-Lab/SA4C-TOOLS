# T055 — sa-todo
code-এর TODO/FIXME comment তালিকা।

## ব্যবহার
    sa-todo src/
    sa-todo --json --fail

সব অপশন: `sa-todo --help`

## সীমা (সৎভাবে)
সরল pattern; string-এর ভেতরের `# TODO`-ও ধরতে পারে।

## Install / Remove
    apt install ./sa-todo_1.0.0_all.deb
    sa remove sa-todo

## Test
    python3 -m unittest discover -s tests -v
