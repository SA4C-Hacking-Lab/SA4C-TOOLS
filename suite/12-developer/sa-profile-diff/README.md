# T099 — sa-profile-diff
দুই lockfile-এর package পার্থক্য।

## ব্যবহার
    sa-profile-diff old/package-lock.json package-lock.json
    sa-profile-diff old.txt requirements.txt

সব অপশন: `sa-profile-diff --help`

## সীমা (সৎভাবে)
package-lock.json, Cargo.lock ও 'name==version' লাইন; yarn/pnpm নেই।

## Install / Remove
    apt install ./sa-profile-diff_1.0.0_all.deb
    sa remove sa-profile-diff

## Test
    python3 -m unittest discover -s tests -v
