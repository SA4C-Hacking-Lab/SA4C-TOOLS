# sa-shift
ভারী কাজ নিজের PC/সার্ভারে SSH দিয়ে চালিয়ে ফল ফোনে আনা।

## ব্যবহার
    sa-shift add pc liton@192.168.0.10
    sa-shift run pc -i src -o app.bin -- gcc src/main.c -o app.bin

## সীমা
- অন্য প্রান্তে Linux/macOS (বা WSL), sh, tar ও দরকারি প্রোগ্রাম লাগবে।
- SSH key সেট না থাকলে কয়েকবার পাসওয়ার্ড চাইবে।
- কাজ চলার সময় সংযোগ কাটলে ফল আসবে না।
- শুধু নিজের বা বিশ্বস্ত সার্ভার ব্যবহার করুন।

## Test
    python3 -m unittest discover -s tests -v
