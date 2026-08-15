#!/bin/bash
set -e

BASE_DIR="$HOME/share-tool-dashboard"

echo "Starting Backend..."
cd "$BASE_DIR/backend"
bash -c "source venv/bin/activate && nohup python3 backend_api.py > $BASE_DIR/backend.log 2>&1 &"
sleep 3

echo "Starting Frontend..."
cd "$BASE_DIR/frontend"
nohup npm run dev -- --host 0.0.0.0 > $BASE_DIR/frontend.log 2>&1 &
sleep 5

echo ""
echo "=== Workspace Ready ==="
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "Swagger:  http://localhost:8000/docs"
