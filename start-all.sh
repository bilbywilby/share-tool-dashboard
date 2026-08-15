#!/bin/bash
set -euo pipefail

cd ~/share-tool-dashboard

# Generate .env if missing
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

# Start Redis if available
if command -v redis-server &> /dev/null; then
    redis-server --daemonize yes || true
fi

# Start Backend
cd ~/share-tool-dashboard/backend
if ! pgrep -f "uvicorn main:app" > /dev/null; then
    source .venv/bin/activate
    nohup uvicorn main:app --reload --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
    sleep 3
fi

# Start Frontend
cd ~/share-tool-dashboard
if ! pgrep -f "vite" > /dev/null; then
    nohup npm run dev > frontend.log 2>&1 &
fi

echo "✅ Services started:"
echo "  - Backend: http://localhost:8000"
echo "  - Frontend: http://localhost:5173"
echo "  - API Docs: http://localhost:8000/docs"
