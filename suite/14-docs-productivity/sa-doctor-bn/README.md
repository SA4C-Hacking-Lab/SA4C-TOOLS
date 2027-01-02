# sa-doctor-bn
অফলাইনে এররের বাংলা ব্যাখ্যা। Offline।

## ব্যবহার
    sa-doctor-bn run -- python app.py
    python app.py 2>&1 | sa-doctor-bn
    sa-doctor-bn error.log

## সীমা
- শুধু তালিকার পরিচিত এরর বোঝে; অচেনা হলে অনুমান করে না। কোনো সমাধান নিজে চালায় না।
- `run` মোডে stderr পাইপ দিয়ে যায়, তাই কিছু প্রোগ্রামের রঙিন আউটপুট বদলাতে পারে।

## Test
    python3 -m unittest discover -s tests -v
