#!/usr/bin/env bash
# Runs every tool's tests. Usage: bash suite/run_tests.sh [category]
cd "$(dirname "$0")"
pass=0; fail=0; none=0
for d in ${1:-*}/*/; do
  [ "$(basename "$d")" = lib ] && continue
  if [ ! -d "$d/tests" ]; then none=$((none+1)); continue; fi
  out=$(cd "$d" && timeout 60 python3 -m unittest discover -s tests 2>&1); rc=$?
  if [ $rc -eq 0 ] && ! grep -q '^Ran 0 ' <<<"$out"; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $d"; fi
done
echo "pass=$pass fail=$fail no-tests=$none"
[ $fail -eq 0 ]
