# T042 — sa-watch
নির্দিষ্ট সময় পরপর command চালিয়ে শুধু পার্থক্য দেখায়।

## ব্যবহার
    sa-watch -n 5 -- ls -l
    sa-watch --exit-on-change -- cat status.txt

সব অপশন: `sa-watch --help`

## সীমা (সৎভাবে)
shell ব্যবহার করে না; pipe লাগলে `-- sh -c '...'`। প্রথম ২০০,০০০ byte তুলনা হয়।

## Install / Remove
    apt install ./sa-watch_1.0.0_all.deb
    sa remove sa-watch

## Test
    python3 -m unittest discover -s tests -v
