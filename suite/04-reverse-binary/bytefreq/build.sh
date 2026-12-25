#!/bin/sh
# Build bytefreq. Works with gcc or clang (Termux: pkg install clang).  Created by Liton Islam
set -e
cd "$(dirname "$0")"
CC_BIN="${CC:-}"
if [ -z "$CC_BIN" ]; then
  for c in cc clang gcc; do
    if command -v "$c" >/dev/null 2>&1; then CC_BIN="$c"; break; fi
  done
fi
if [ -z "$CC_BIN" ]; then
  echo "error: no C compiler found. Termux: pkg install clang" >&2
  exit 1
fi
echo "building with $CC_BIN ..."
"$CC_BIN" -O2 -std=gnu99 -Wall -Wextra -o bytefreq bytefreq.c -lm
echo "done: $(pwd)/bytefreq"
echo "try:  ./bytefreq -h"
