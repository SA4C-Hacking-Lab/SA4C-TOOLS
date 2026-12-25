# T061 — sa-apk-verify
APK-র checksum ও signature যাচাই।

## ব্যবহার
    sa-apk-verify app.apk
    sa-apk-verify app.apk --sha256 HEX

সব অপশন: `sa-apk-verify --help`

## সীমা (সৎভাবে)
apksigner না থাকলে signature যাচাই হয় না (exit 3); নিজে cryptographic যাচাই করে না।

## Install / Remove
    apt install ./sa-apk-verify_1.0.0_all.deb
    sa remove sa-apk-verify

## Test
    python3 -m unittest discover -s tests -v
