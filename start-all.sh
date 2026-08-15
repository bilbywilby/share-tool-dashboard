#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard

if [ ! -f .env ]; then
    python3 -c "
import secrets
with open('.env', 'w') as f:
    f.write('DATABASE_URL=sqlite:///./share_tool.db\n')
    f.write(f'SECRET_KEY={secrets.token_urlsafe(32)}\n')
    f.write('PORT=8000\n')
    f.write('DB_USER=sharetool\n')
    f.write('DB_PASSWORD=local_dev_pass\n')
    f.write('DB_NAME=sharetool\n')
"
fi

export $(grep -v '^#' .env | xargs)

if command -v redis-server &> /dev/null; then
    redis-server --daemonize yes || true
fi

cd ~/share-tool-dashboard/backend
if ! pgrep -f "uvicorn main:app" > /dev/null; then
    source .venv/bin/activate
    uvicorn main:app --reload --host 0.0.0.0 --port 8000 > backend.log 2>uvicorn main:app --reload --host 0.0.0.0 --port 80001 &
    sleep 3
fi

cd ~/share-tool-dashboard
if ! pgrep -f "vite" > /dev/null; then
    npm run dev &
fi
