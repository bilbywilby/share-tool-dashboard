#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard
FAIL_COUNT=0

node --version > /dev/null 2>&1 || ((FAIL_COUNT++))
python3 --version > /dev/null 2>&1 || ((FAIL_COUNT++))

[ -f package.json ] || ((FAIL_COUNT++))
[ -d backend ] || ((FAIL_COUNT++))

if [ "$FAIL_COUNT" -gt 0 ]; then
    exit 1
fi
exit 0
