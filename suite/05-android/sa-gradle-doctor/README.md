# T063 — sa-gradle-doctor
Gradle project-এর সাধারণ সমস্যা, কিছু না চালিয়ে।

## ব্যবহার
    sa-gradle-doctor .

সব অপশন: `sa-gradle-doctor --help`

## সীমা (সৎভাবে)
সরল pattern দিয়ে পড়ে; build সফল হবে তার নিশ্চয়তা নয়।

## Install / Remove
    apt install ./sa-gradle-doctor_1.0.0_all.deb
    sa remove sa-gradle-doctor

## Test
    python3 -m unittest discover -s tests -v
