# sa-model-scan
AI মডেল ফাইল লোড না করে ঝুঁকি পরীক্ষা। Offline।

## ব্যবহার
    sa-model-scan model.pt model.safetensors model.gguf
Exit: 0 চিহ্ন নেই, 1 অচেনা import, 2 বিপজ্জনক, 3 পরীক্ষা অসম্পূর্ণ

## সীমা
- pickle/PyTorch, npy/npz, safetensors, GGUF। অন্য ফরম্যাট বা 200 MB-এর বড় pickle হলে exit 3।
- মডেলের আচরণ বা লোডারের বাগ ধরে না; পরিষ্কার ফল পূর্ণ প্রমাণ নয়।

## Test
    python3 -m unittest discover -s tests -v
