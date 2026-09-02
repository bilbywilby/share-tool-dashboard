#!/bin/bash
# Share-Tool Backend Startup Script
# Version: 2.4.1

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Starting Share-Tool Backend..."
echo "   Directory: $(pwd)"

# Activate virtual environment
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
    echo "Virtual environment activated"
else
    echo "ERROR: Virtual environment not found"
    exit 1
fi

# Check JWT secret
if [ ! -f ".jwt_secret" ]; then
    echo "Generating JWT secret..."
    python3 -c "import secrets; print(secrets.token_urlsafe(32))" > .jwt_secret
fi

# Kill existing server
pkill -f "uvicorn main:app" 2>/dev/null || true
sleep 1

echo "Starting server on http://0.0.0.0:8000"
echo "Docs: http://localhost:8000/docs"
echo "Health: http://localhost:8000/health"

exec uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
