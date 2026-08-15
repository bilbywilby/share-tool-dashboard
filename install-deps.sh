#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard

NODE_VERSION=$(node --version 2>/dev/null | sed 's/v//')
REQUIRED_VERSION=18

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$NODE_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    exit 1
fi

if [ -d node_modules ]; then
    AVAILABLE_SPACE=$(df -k . | awk 'NR==2 {print $4}')
    if [ "$AVAILABLE_SPACE" -gt 1048576 ]; then
        tar -czf node_modules.backup.$(date +%Y%m%d%H%M%S).tgz node_modules
    fi
fi

rm -rf node_modules package-lock.json
npm install --legacy-peer-deps

CRITICAL_PACKAGES=("react" "vite" "typescript")
for pkg in "${CRITICAL_PACKAGES[@]}"; do
    if [ ! -d "node_modules/$pkg" ]; then
        exit 1
    fi
done
