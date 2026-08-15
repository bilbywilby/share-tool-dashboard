#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard

pkill -f "vite" 2>/dev/null || true
pkill -f "uvicorn main:app" 2>/dev/null || true

if command -v docker-compose &> /dev/null; then
    cd docker
    docker-compose down 2>/dev/null || true
    cd ..
fi

pkill -f "redis-server" 2>/dev/null || true
