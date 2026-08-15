#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$HOME/repo-backups/share-tool-dashboard"

mkdir -p "$BACKUP_DIR/$TIMESTAMP"

tar --exclude='node_modules' \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='.venv' \
    --exclude='.env' \
    -czf "$BACKUP_DIR/$TIMESTAMP/share-tool-${TIMESTAMP}.tar.gz" .

ls -t "$BACKUP_DIR"/share-tool-*.tar.gz 2>/dev/null | tail -n +11 | xargs -r rm -f
