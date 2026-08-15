#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard
mkdir -p .github/workflows

cat > .github/workflows/ci.yml << 'CI_EOF'
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-node@v4
      with: { node-version: 18.x }
    - run: npm ci
    - run: npm run build
    - uses: actions/setup-python@v5
      with: { python-version: '3.11' }
    - run: pip install -r backend/requirements.txt
CI_EOF
