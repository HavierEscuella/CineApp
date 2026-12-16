#!/usr/bin/env bash
# Fails when any given file is longer than MAX_LINES (CODE_STYLE.md, section 2).
MAX_LINES=200
status=0
for file in "$@"; do
  lines=$(wc -l < "$file")
  if [ "$lines" -gt "$MAX_LINES" ]; then
    echo "$file has $lines lines (max $MAX_LINES)"
    status=1
  fi
done
exit $status
