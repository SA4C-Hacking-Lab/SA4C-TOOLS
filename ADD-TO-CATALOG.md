# sa-netscan যোগ করার নিয়ম

এই zip-টা রেপোর রুটে extract করুন (এটা `suite/01-recon-network/sa-netscan/...` পাথ তৈরি করবে,
ঠিক অন্য tool-গুলোর মতো একই কাঠামোয়)।

তারপর `suite/catalog.json`-এর array-তে এই entry-টা যোগ করুন
(অন্য tool-গুলোর সাথে একই bracket-এর ভেতর, কোনো কমা বাদ না দিয়ে):

    {"name": "sa-netscan", "category": "01-recon-network", "source": "sa-100", "path": "suite/01-recon-network/sa-netscan"}

এরপর `python3 suite-build/build_debs.py` চালালে `sa4c-netscan` নামে .deb তৈরি হবে এবং
`01-recon-network` category-র meta-package-এও যোগ হয়ে যাবে। আলাদা কিছু করতে হবে না।
