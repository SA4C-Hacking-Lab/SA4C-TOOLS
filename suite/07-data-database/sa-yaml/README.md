# T007 — sa-yaml
YAML যাচাই, format ও JSON-এ/থেকে রূপান্তর। Offline। মূল ফাইল বদলায় না।

## ব্যবহার
    sa-yaml check compose.yml ci.yml
    sa-yaml fmt config.yml > new.yml
    sa-yaml to-json config.yml
    sa-yaml from-json data.json
    sa-yaml --help

- **fmt comment ও মূল quoting রাখে না।**
- true/false ছাড়া yes/no/on/off, `22:22` ও তারিখ লেখা হিসেবেই থাকে। পুরোনো YAML 1.1 ব্যবহার করে
  এমন প্রোগ্রাম এগুলো অন্যভাবে পড়তে পারে।
- একাধিক document থাকলে to-json একটি array দেয়।
- Duplicate key, অতিরিক্ত alias expansion ও 10 MB-এর বড় ফাইল বাতিল।

## Install / Remove
    apt install ./sa-yaml_1.0.0_all.deb
    sa remove sa-yaml

## Third party
PyYAML 6.0.3, MIT (`vendor/yaml/LICENSE`)।

## Test
    python3 -m unittest discover -s tests -v
