# sa-recipe
সফল কমান্ড রেকর্ড করে পুনরায় চালানো। Offline।

## ব্যবহার
    sa-recipe record setup            # তারপর কমান্ড লিখুন, শেষে done
    sa-recipe do build -- make
    sa-recipe add hi -- echo '{{name}}'
    sa-recipe run hi name=Liton --yes
    sa-recipe list | show NAME | delete NAME | export NAME FILE | import NAME FILE

## সীমা
- `record`-এর ধাপে variable লিখুন "$name" আকারে, `add`/`do`-এ {{name}}।
- প্রতিটি ধাপ আলাদা shell-এ চলে; `export`/`source` পরের ধাপে থাকে না।
- গোপন তথ্য ধরার নিয়ম সব কিছু ধরবে না। অন্যের রেসিপি পড়ে তবে চালান।

## Test
    python3 -m unittest discover -s tests -v
