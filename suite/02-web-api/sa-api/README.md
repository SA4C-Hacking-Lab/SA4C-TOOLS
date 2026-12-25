# T015 — sa-api
নিজের বা অনুমতি আছে এমন API পরীক্ষা: একটি request, অথবা JSON collection।

## ব্যবহার
    sa-api https://api.example.com/users -i
    sa-api URL -X PUT -j @body.json -H 'X-Id: 1'
    export SA_API_TOKEN=...; sa-api --run tests.json
    sa-api --help

## Collection
    {"base": "https://api.example.com",
     "requests": [{"name": "me", "path": "/me", "expect": 200,
                   "headers": {"Authorization": "Bearer ${SA_API_TOKEN}"}}]}

- শুধু `SA_API_*` variable পড়ে। তবু অচেনা collection চালানোর আগে URL দেখে নিন।
- Redirect অনুসরণ করে না। Token command line-এ লিখলে shell history-তে থেকে যেতে পারে।
- Response body যেমন আছে তেমন দেখায়; তাতে গোপন তথ্য থাকতে পারে।
- Load testing বা scanning করে না।

## Install / Remove
    apt install ./sa-api_1.0.0_all.deb
    sa remove sa-api

## Test (internet লাগে না)
    python3 -m unittest discover -s tests -v
