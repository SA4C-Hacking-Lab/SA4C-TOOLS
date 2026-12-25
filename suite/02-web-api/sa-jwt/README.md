# T088 — sa-jwt
JWT decode ও মেয়াদ, offline।

## ব্যবহার
    cat token.txt | sa-jwt

সব অপশন: `sa-jwt --help`

## সীমা (সৎভাবে)
signature যাচাই করে না, তাই এর ফল দেখে token বিশ্বাস করবেন না।

## Install / Remove
    apt install ./sa-jwt_1.0.0_all.deb
    sa remove sa-jwt

## Test
    python3 -m unittest discover -s tests -v
