# T065 — sa-deb-make
folder থেকে SA4C prefix-এর .deb।

## ব্যবহার
    sa-deb-make myfiles --name hello --ver 1.0.0

সব অপশন: `sa-deb-make --help`

## সীমা (সৎভাবে)
maintainer script (postinst ইত্যাদি) সমর্থন করে না।

## Install / Remove
    apt install ./sa-deb-make_1.0.0_all.deb
    sa remove sa-deb-make

## Test
    python3 -m unittest discover -s tests -v
